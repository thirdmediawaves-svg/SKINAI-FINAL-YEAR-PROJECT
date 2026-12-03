"""Image quality / analysis test with generated faces (run tests/make_faces.py first).
usage: python tests/photo_test.py http://127.0.0.1:8000"""
import json, os, sys, time, urllib.error, urllib.request
BASE = sys.argv[1].rstrip("/"); D = os.path.join(os.path.dirname(__file__), "faces")

def req(method, path, body=None, token=None, files=None, fields=None):
    headers, data = {}, None
    if token: headers["Authorization"] = f"Bearer {token}"
    if body is not None: data = json.dumps(body).encode(); headers["Content-Type"] = "application/json"
    if files or fields:
        bd = "----skinai"; parts = []
        for k, v in (fields or {}).items(): parts.append(f'--{bd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for k, (fn, content, ct) in (files or {}).items():
            parts.append(f'--{bd}\r\nContent-Disposition: form-data; name="{k}"; filename="{fn}"\r\nContent-Type: {ct}\r\n\r\n'.encode() + content + b"\r\n")
        data = b"".join(parts) + f"--{bd}--\r\n".encode(); headers["Content-Type"] = f"multipart/form-data; boundary={bd}"
    r = urllib.request.Request(BASE + path, data=data, method=method, headers=headers); t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(r, timeout=60) as resp: code, out = resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e: code, out = e.code, json.loads(e.read() or b"null")
    return code, out, round(1000 * (time.perf_counter() - t0))

u = f"photo{int(time.time())}@example.com"
req("POST", "/api/auth/register", {"name": "Photo Tester", "email": u, "password": "pass1234"})
tok = req("POST", "/api/auth/login", {"email": u, "password": "pass1234"})[1]["token"]
req("PUT", "/api/questionnaire", {"skin_feel": "comfortable", "breakouts": "never", "dry_patches": "never", "dark_spots": "none"}, tok)
expected = {"dark.jpg": "Lighting", "blurry.jpg": "Sharpness", "notimage.jpg": "File", "small.jpg": None, "good.jpg": None, "oily_acne.jpg": None}
ok = True
for fn, fail in expected.items():
    code, out, ms = req("POST", "/api/analysis", token=tok, fields={"consent": "true"}, files={"photo": (fn, open(os.path.join(D, fn), "rb").read(), "image/jpeg")})
    failed = [c["name"] for c in out.get("quality", {}).get("checks", []) if not c["passed"]] if code == 200 else [str(code)]
    accepted = code == 200 and out.get("accepted")
    good = (accepted and fail is None) or (not accepted and fail in failed)
    ok &= good
    print(f"{fn:14} {'ACCEPTED' if accepted else 'rejected ' + ','.join(failed):28} {ms:4} ms  {'OK' if good else 'UNEXPECTED'}",
          f"features={out['profile']['image_features']}" if accepted else "")
req("DELETE", "/api/account", token=tok)
print("PHOTO TESTS", "PASSED" if ok else "FAILED")
