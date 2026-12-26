import app
P={"diet":"veg","allergens":["peanuts"],"city":"Bengaluru"}
def test_guardrails():
    ok=[d for d in app.D.values() if not app.violation(d,P)]
    assert ok and all(d["veg_type"]=="veg" and "peanut" not in d["allergens"] for d in ok)
def test_closed_restaurants_excluded():
    assert all(app.R[d["restaurant_id"]]["is_open"] for d in app.D.values() if not app.violation(d,P))
def test_free_text_allergy():
    for text in ["peanut allergy","Peanuts","nuts"]:
        assert app.violation(app.D["D0167"],{**P,"allergens":[text]})=="contains your allergen"
