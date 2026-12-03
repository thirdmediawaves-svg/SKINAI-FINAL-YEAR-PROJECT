"""End-to-end API test for SkinAI (run against a started server).
usage: python tests/api_test.py http://127.0.0.1:8000 [admin_password]"""
import json, sys, time, urllib.request, urllib.error
BASE = sys.argv[1].rstrip('/')
results = []
def req(method, path, body=None, token=None, form=None, expect=200):
    data, headers = None, {}
    if token: headers["Authorization"] = f"Bearer {token}"
    if body is not None:
        data = json.dumps(body).encode(); headers["Content-Type"] = "application/json"
    if form is not None:
        boundary = "----skinai"; parts = []
        for k, v in form.items():
            parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n")
        data = ("".join(parts) + f"--{boundary}--\r\n").encode(); headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
    r = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            code, out = resp.status, json.loads(resp.read().decode() or "null")
    except urllib.error.HTTPError as e:
        code, out = e.code, json.loads(e.read().decode() or "null")
    ms = round(1000 * (time.perf_counter() - t0))
    assert code == expect, f"{method} {path}: expected {expect}, got {code}: {out}"
    results.append((method, path, code, ms))
    return out

u = f"t{int(time.time())}@example.com"
print(req("GET", "/api/health"))
req("POST", "/api/auth/register", {"name": "Test User", "email": u, "password": "pass1234"}, expect=201)
req("POST", "/api/auth/register", {"name": "Test User", "email": u, "password": "pass1234"}, expect=409)
req("POST", "/api/auth/register", {"name": "T", "email": "bad", "password": "short"}, expect=422)
req("POST", "/api/auth/login", {"email": u, "password": "wrong"}, expect=401)
tok = req("POST", "/api/auth/login", {"email": u, "password": "pass1234"})["token"]
adm = req("POST", "/api/auth/login", {"email": "admin@skincare.local", "password": sys.argv[2] if len(sys.argv) > 2 else "Admin@123"})
assert adm["dashboard"] == "admin"; A = adm["token"]
req("POST", "/api/analysis", form={"consent": "false"}, token=tok, expect=400)          # questionnaire first
req("PUT", "/api/questionnaire", {"skin_feel": "oily_tzone", "breakouts": "often", "dry_patches": "never", "dark_spots": "some", "allergies": ["fragrance"]}, token=tok)
a1 = req("POST", "/api/analysis", form={"consent": "false"}, token=tok)
assert a1["accepted"] and a1["profile"]["skin_type"] == "combination"
r1 = req("POST", "/api/routine", token=tok)
rt = r1["routine"]; steps = [s["step"] for s in rt["AM"]]
assert steps == sorted(steps, key=lambda x: {"cleanser": 1, "treatment": 2, "moisturizer": 3, "sunscreen": 4}[x]) and "sunscreen" in steps
assert all("fragrance" not in (s.get("allergy_tags") or []) for s in rt["AM"] + rt["PM"])
print("routine:", rt["explanation_source"], "| AM:", [s["name"] for s in rt["AM"]], "| excluded:", [e["name"] if isinstance(e, dict) else e for e in rt["excluded"]][:3])
req("PUT", "/api/questionnaire", {"skin_feel": "oily_tzone", "breakouts": "sometimes", "dry_patches": "never", "dark_spots": "none", "allergies": ["fragrance"]}, token=tok)
a2 = req("POST", "/api/analysis", form={"consent": "false"}, token=tok)
cmp = req("GET", f"/api/history/compare?first={a1['analysis_id']}&second={a2['analysis_id']}", token=tok)
print("compare:", cmp["summary"], [(c["concern"], c["change"]) for c in cmp["concerns"]])
req("GET", f"/api/history/compare?first={a1['analysis_id']}&second=999999", token=tok, expect=404)
req("POST", "/api/feedback", {"routine_id": r1["routine_id"], "rating": 4, "comment": "Helpful routine"}, token=tok, expect=201)
req("POST", "/api/feedback", {"routine_id": r1["routine_id"], "rating": 9}, token=tok, expect=422)
req("POST", "/api/feedback", {"routine_id": 999999, "rating": 4}, token=tok, expect=404)
h = req("GET", "/api/history", token=tok); assert h["routines"][0]["rating"] == 4 and len(h["analyses"]) == 2
assert req("PUT", "/api/profile", {"name": "Renamed User"}, token=tok)["user"]["name"] == "Renamed User"
req("PUT", "/api/password", {"current_password": "wrong", "new_password": "newpass99"}, token=tok, expect=400)
req("PUT", "/api/password", {"current_password": "pass1234", "new_password": "newpass99"}, token=tok)
req("POST", "/api/auth/login", {"email": u, "password": "newpass99"})
req("POST", "/api/auth/forgot-password", {"email": u}); req("POST", "/api/auth/forgot-password", {"email": "nobody@example.com"})
links = req("GET", "/api/admin/reset-links", token=A)["links"]
mine = [l for l in links if l["email"] == u]; assert len(mine) == 1, links
token = mine[0]["link"].split("token=")[1]
assert req("GET", f"/api/auth/reset-password/check?token={token}")["valid"] is True
req("POST", "/api/auth/reset-password", {"token": "x" * 30, "password": "abc12345"}, expect=400)
req("POST", "/api/auth/reset-password", {"token": token, "password": "final1234"})
assert req("GET", f"/api/auth/reset-password/check?token={token}")["valid"] is False
req("POST", "/api/auth/login", {"email": u, "password": "final1234"})
assert not [l for l in req("GET", "/api/admin/reset-links", token=A)["links"] if l["email"] == u]
req("GET", "/api/admin/feedback", token=tok, expect=403); req("GET", "/api/admin/feedback", expect=401)
fb = req("GET", "/api/admin/feedback", token=A); assert fb["count"] >= 1 and any(f["comment"] == "Helpful routine" for f in fb["feedback"])
rep = req("GET", "/api/admin/model-report", token=A)
print("model report: cnn =", rep["cnn"]["status"], "| engine checks:", rep["engine"]["checks"])
assert rep["engine"]["checks"]["passed"]
st = req("GET", "/api/admin/stats", token=A); assert "feedback" in st and "avg_rating" in st
# lockout: 3 wrong passwords -> 423
u2 = f"lock{int(time.time())}@example.com"
req("POST", "/api/auth/register", {"name": "Lock Test", "email": u2, "password": "pass1234"}, expect=201)
req("POST", "/api/auth/login", {"email": u2, "password": "x1"}, expect=401); req("POST", "/api/auth/login", {"email": u2, "password": "x1"}, expect=401)
req("POST", "/api/auth/login", {"email": u2, "password": "x1"}, expect=423); req("POST", "/api/auth/login", {"email": u2, "password": "pass1234"}, expect=423)
# public endpoints
assert len(req("GET", "/api/public/ingredients")["ingredients"]) >= 20
d = req("POST", "/api/public/demo-routine", {"skin_type": "oily", "concerns": ["acne"], "allergies": [], "sensitive": False, "pregnant": False, "budget": "medium"})
assert d["AM"] and d["PM"]
req("DELETE", "/api/account", token=tok); req("POST", "/api/auth/login", {"email": u, "password": "final1234"}, expect=401)
tok2 = req("POST", "/api/auth/login", {"email": u2, "password": "pass1234"}, expect=423)   # still locked
print(f"\nALL {len(results)} API CHECKS PASSED  | slowest: {max(results, key=lambda r: r[3])}")
json.dump(results, open("tests/api_results.json", "w"))
