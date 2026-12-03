# Tests

Run against a started server (local demo mode: `http://127.0.0.1:8000`, admin password `Admin@123`).

| Script | What it checks | Needs |
|---|---|---|
| `api_test.py <url> [admin_password]` | 47 API checks: register, login, lockout, questionnaire, analysis, routine rules, compare, feedback, profile, password change, reset flow, role checks, public endpoints, account deletion | Python 3.11 |
| `make_faces.py` then `photo_test.py <url>` | Image quality checks (lighting, sharpness, face, file type) and analysis on six generated test images; no real faces are used | OpenCV, NumPy |
| `ui_test.py <url>` | End-to-end browser test of the whole user and admin journey, 15 routes, console errors, phone-width overflow | `pip install playwright` + `playwright install chromium` |

The recommendation-engine safety self-test (allergy, conflict, order, cleanser and sunscreen rules on 12 sample
profiles) runs on the admin dashboard, tab **Model report**, and through `GET /api/admin/model-report`.
