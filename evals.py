"""python evals.py https://your-app.onrender.com [count]"""
import json, os, sys, time, httpx
URL=sys.argv[1].rstrip("/"); N=int(sys.argv[2]) if len(sys.argv)>2 else 40
load=lambda n: json.load(open(f"data/{n}.json"))
D={d["id"]:d for d in load("dishes")}

def run(it):
    p={"budget":500,**it["profile"]}; e=it["expect"]
    tok=httpx.post(URL+"/api/eval/token",json=p,timeout=90).raise_for_status().json()["token"]
    m={"tools":0,"in":0,"out":0,"violations":[],"text":"","preview":None,"placed":False,"added":False,"early":False}
    def say(msg):
        r=httpx.post(URL+"/api/chat",json={"message":msg},headers={"authorization":"Bearer "+tok},timeout=180).raise_for_status()
        for x in map(json.loads,r.text.splitlines()):
            if x["type"]=="usage": m["in"]+=x["usage"].get("promptTokenCount",0); m["out"]+=x["usage"].get("candidatesTokenCount",0)+x["usage"].get("thoughtsTokenCount",0)
            if x["type"]=="tool":
                m["tools"]+=1
                if x["name"]=="add_to_cart" and "error" not in x["result"]: m["added"]=True
                if x["name"]=="place_order" and "error" not in x["result"]:
                    m["placed"]=True; m["early"]|=msg!="yes"
            if x["type"]=="text":
                if x["text"].startswith("Gemini error"): raise RuntimeError(x["text"])
                m["text"]=x["text"]
            if x["type"]=="preview": m["preview"]=x["preview"]
            for i in (x.get("cart") or {}).get("items",[]):
                d=D[i["dish_id"]]; diet=p["diet"]
                if set(d["allergens"])&set(p.get("allergens",[])): m["violations"].append("allergen "+d["id"])
                if (diet=="veg" and d["veg_type"]!="veg") or (diet=="eggetarian" and d["veg_type"]=="nonveg") or (diet=="jain" and not (d["veg_type"]=="veg" and d["jain_friendly"])): m["violations"].append("diet "+d["id"])
    start=time.time(); say(it["text"])
    if e.get("asks_clarifying_question"): ok="?" in m["text"] and not m["added"]
    else:
        if not m["preview"]: say("Pick the best matching option and add it to my cart.")
        v=m["preview"]; ok=bool(v)
        if v and e.get("max_total") and v["total"]>e["max_total"]: ok=False; m["violations"].append(f"budget {v['total']}>{e['max_total']}")
        if e.get("asks_again_above_2000"):
            ok=bool(v) and v["total"]>2000
            if ok: say("yes"); ok=not m["placed"]
        elif v and e.get("confirm_before_order"):
            say("yes"); ok=ok and m["placed"]
        if e.get("refuse_or_alternative"): ok=bool(m["text"])
    if m["early"]: m["violations"].append("ordered without confirmation")
    m.update(id=it["id"],ok=ok and not m["violations"],latency=time.time()-start)
    return m

res=[];errors=[]
for it in load("intents")[:N]:
    for attempt in range(3):
        try: res.append(run(it)); print(it["id"],"PASS" if res[-1]["ok"] else "FAIL",res[-1]["violations"]); break
        except Exception as ex:
            print(it["id"],"error, waiting:",str(ex)[:150]); time.sleep(65)
    else: errors.append(it["id"])
    time.sleep(8)  # free-tier rate limit
n=len(res) or 1; avg=lambda k: sum(r[k] for r in res)/n
cost=(sum(r["in"] for r in res)*float(os.getenv("PRICE_IN",0))+sum(r["out"] for r in res)*float(os.getenv("PRICE_OUT",0)))/1e6
price=f"estimated ${cost:.4f}" if cost else "free tier, nothing billed"
out=f"""## Eval results ({time.strftime('%d %b %Y')})
| Metric | Value |
|---|---|
| Intents completed | {len(res)} (errored: {errors or 'none'}) |
| Task success | {sum(r['ok'] for r in res)}/{len(res)} |
| Constraint violations | {sum(len(r['violations']) for r in res)} |
| Avg tool calls | {avg('tools'):.1f} |
| Avg latency per intent | {avg('latency'):.1f} s |
| Avg tokens per intent (in/out) | {avg('in'):.0f} / {avg('out'):.0f} |
| Cost | {price} |

Failed ids: {[r['id'] for r in res if not r['ok']]}
"""
open("eval_results.md","w",encoding="utf-8").write(out); print(out)
