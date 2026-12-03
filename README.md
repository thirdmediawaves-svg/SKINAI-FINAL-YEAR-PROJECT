# SkinAI: AI-Powered Personalized Skincare Recommendation System

Final Year Project, Department of Computer Science, The University of Faisalabad (BS Software Engineering).
Team: Noor Fatima (2023-BS-SE-026), Rimsha Liaqat (2023-BS-SE-164), Ali Akbar (2023-BS-SE-042). Supervisor: Rana Hassam Ahmed.

SkinAI is a full website plus web app. Visitors read about the product on 10 long, illustrated public pages, **sign up**, **log in**, answer a skin questionnaire, **upload a selfie**, and get a safe, brand-neutral morning and night routine with a reason for every step. The administrator logs in on the same page and gets the admin dashboard.

**To put it online (GitHub → Neon → Render), follow [`DEPLOYMENT.md`](DEPLOYMENT.md).**

---

## 1. Pages

| URL | Page | Highlights |
|---|---|---|
| `/` | Home | floating picture collage, the problem, 3 steps, routine shown as a product label with an AM / PM switch, skin-type explorer, feature grid, ingredient shelf, comparison table, guides, team, FAQ |
| `/how-it-works` | How it works | the 8 steps with pictures, good and bad selfie examples, how answers and photo are weighed (interactive), the 5 safety rules, routine order, the 4 layers |
| `/features` | Features | **live engine demo** (no account needed), 6 feature stories, safety modes, the two dashboards, 12 smaller features, roadmap, comparison |
| `/ingredients` | Ingredient library | 6 ingredient families, **live** searchable library from the database, **clash checker**, how to read a label, AM / PM lists, the 8 allergy tags |
| `/skin-guide`, `/skin-guide/<article>` | Skin guide | 6 articles, skin-type cheat sheet, 8 myth cards that flip, seasonal routines, glossary |
| `/pricing` | Pricing | Free plan (live) and planned Premium / Clinic plans, monthly / yearly switch, full comparison table, shelf-cost calculator |
| `/about` | About | story, mission, team and supervisor, project stages, objectives, tools |
| `/faq` | FAQ | 24 questions with search, topic cards and category tabs, photo troubleshooting, glossary |
| `/contact` | Contact | topic picker and a working form (saved to the database and shown in the admin dashboard) |
| `/privacy` | Privacy and terms | the policy in six sentences, the life of a selfie, full policy, your controls, security table |
| `/register`, `/login` | Sign up, Log in | password strength meter, show / hide password, terms checkbox, role-based redirect |
| `/dashboard` | User dashboard (login required) | questionnaire, selfie analysis, routine, history, privacy, delete account |
| `/admin` | Admin dashboard (admin only) | stats, ingredients, users, contact messages, newsletter subscribers, change log |

Every page has floating pictures and stickers, a moving text band, and a newsletter form in the footer. Animations switch off automatically for people who set "reduce motion" on their device.

### Where the pictures come from
All 87 pictures are original drawings made by code in `backend/app/pictures.py`. The server draws them into `backend/app/static/assets/img` every time it starts, so they are **not stored in the repository** (this keeps the project under GitHub's 100-files-per-upload limit). To redraw them by hand: `cd backend` then `python -m app.pictures`.

---

## 2. Run it on your laptop

You need **Python 3.11**. PostgreSQL is optional locally (without it the app uses SQLite demo mode).

**Windows:** double-click `run_windows.bat`. **Mac / Linux:** `chmod +x run_mac_linux.sh && ./run_mac_linux.sh`.

Manual way:
```bash
cd backend
python -m venv .venv
# Windows:  .venv\Scripts\activate      Mac/Linux:  source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open **http://127.0.0.1:8000**. API documentation: **http://127.0.0.1:8000/docs**.

To use your local PostgreSQL: copy `backend/database_url.example.txt` to `backend/database_url.txt` and put your password in it (the start scripts read it).

### Accounts
| Role | Email | Password |
|---|---|---|
| Administrator | `admin@skincare.local` | `Admin@123` locally; on Render the value of `SKINCARE_ADMIN_PASSWORD` |
| User | sign up on `/register` | at least 8 characters with a letter and a number |

### Settings (environment variables)
| Variable | Meaning | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string (Neon in production) | empty → SQLite demo mode |
| `SKINCARE_JWT_SECRET` | secret used to sign login tokens | a demo value: **change it in production** |
| `SKINCARE_ADMIN_EMAIL` / `SKINCARE_ADMIN_PASSWORD` | first admin account | `admin@skincare.local` / `Admin@123` |
| `SKINCARE_UPLOADS` | folder for selfies | `backend/uploads` |

---

## 3. Editing the website

The React source is in `frontend/src`. The built files the server sends to the browser are in `backend/app/static` and are **already built**, so Node.js is not needed to run or deploy. After changing the frontend:

```bash
cd frontend
npm install
npm run build
```

---

## 4. Project structure

```
skinai-website/
├── DEPLOYMENT.md                    GitHub → Neon → Render guide
├── render.yaml · .python-version    Render settings
├── run_windows.bat / run_mac_linux.sh
├── backend/
│   ├── requirements.txt
│   └── app/
│       ├── main.py                  API + serves every website page; draws the pictures on start
│       ├── pictures.py              draws the 87 website pictures as SVG
│       ├── config.py · database.py · security.py · schemas.py · seed_data.py
│       ├── routers/
│       │   ├── auth.py              register, login, lockout, me
│       │   ├── user.py              questionnaire, analysis, routine, history, photos, delete account
│       │   ├── admin.py             ingredients, users, stats, change log, messages, subscribers
│       │   └── public.py            ingredient library, site stats, live demo, contact form, newsletter
│       ├── services/                image_quality.py · skin_analysis.py · recommender.py
│       └── static/                  built website: index.html, favicon.svg, assets/app.js, assets/app.css, assets/fonts
├── frontend/
│   ├── package.json · index.html · copy-static.mjs · public/favicon.svg
│   └── src/
│       ├── main.jsx                 routes + protected pages
│       ├── router.jsx               small client-side router (real URLs, back button)
│       ├── api.js                   fetch wrapper that adds the login token
│       ├── pictures.js              where picture files are loaded from
│       ├── components/Layout.jsx    navbar, mobile menu, footer, newsletter
│       ├── components/kit.jsx       pictures, stickers, colour bands, marquee, accordion, tabs, call to action
│       ├── components/ui.jsx        cards, alerts, bars and buttons used by the dashboards
│       ├── content/                 articles, FAQs, skin types, ingredient families, myths, glossary
│       ├── pages/                   Home, HowItWorks, Features, Ingredients, Guide, Pricing, About, Help (FAQ + Contact),
│       │                            Privacy, Auth, UserDashboard, AdminDashboard
│       └── styles.css               the whole design
├── ml/train_skin_model.py           CNN training: MobileNetV2 transfer learning + report.json
└── tests/                           API, photo and browser test scripts (see tests/README.md)
```

---

## 5. API endpoints

| Method | Path | Who |
|---|---|---|
| POST | `/api/auth/register` · `/api/auth/login` | anyone |
| GET | `/api/auth/me` | logged in |
| GET | `/api/public/ingredients` · `/api/public/stats` | anyone |
| POST | `/api/public/demo-routine` (runs the real engine on a sample profile, saves nothing) | anyone |
| POST | `/api/public/contact` · `/api/public/newsletter` | anyone |
| GET/PUT | `/api/questionnaire` | user |
| POST | `/api/analysis` (form: consent, photo) · `/api/routine` | user |
| GET | `/api/history` | user |
| DELETE | `/api/photos` · `/api/account` | user |
| GET/POST/PUT/DELETE | `/api/admin/ingredients` | admin |
| GET/PATCH | `/api/admin/users` | admin |
| GET/PATCH/DELETE | `/api/admin/messages` | admin |
| GET | `/api/admin/subscribers` · `/api/admin/stats` · `/api/admin/change-log` | admin |
| GET | `/api/health` | anyone (shows which database is connected) |

---

## 6. How it works (for the viva)

**Architecture (3 layers, as in the SRS):**
React web app (presentation) → FastAPI REST API (application) → PostgreSQL (data). The browser sends JSON or the photo to `/api/...`. Every protected request carries a **JWT token** in the `Authorization` header.

**Login and roles.** `POST /api/auth/login` checks the password with **bcrypt**. A wrong password increases a counter, and 3 wrong attempts lock the account for 15 minutes. On success the server returns a token that contains the user id and **role**, plus `dashboard: "user"` or `"admin"`. The app opens the matching dashboard. Every admin route uses `require_admin`, so a normal user gets **403 Forbidden** even if they type the URL themselves. Admins can't register; the first admin is created automatically on first start.

**Photo quality check** (`image_quality.py`, OpenCV):
1. **Resolution**: the shortest side must be at least 200 px.
2. **Lighting**: average grey level between 60 and 215.
3. **Sharpness**: variance of the **Laplacian** must be at least 60. A blurry image has few sharp edges, so the variance is low.
4. **Face**: OpenCV's **Haar cascade** face detector, and the face must fill at least 6% of the photo.
5. If everything passes, the face is cropped with a 15% margin and **resized to 224×224**, the input size MobileNetV2 needs.

**Skin profile** (`skin_analysis.py`). Until the CNN is trained on the collected dataset, 70% of the result comes from the questionnaire and 30% from three image measurements:
- **shine**: bright, low-saturation pixels, a sign of oiliness
- **redness**: high a* in LAB colour, a sign of acne or irritation
- **tone unevenness**: spread of brightness, a sign of pigmentation

A concern counts as "detected" at 50% or more. When `ml/train_skin_model.py` has produced the model, it replaces the image measurements inside `analyze()`, and nothing else in the system changes; its test accuracy and per-Fitzpatrick fairness figures appear on the admin "Model report" page.

**Recommendation engine** (`recommender.py`):
1. **Filter**: remove ingredients whose allergy tags match the user's allergies, and remove retinol if the user is pregnant. The removed items are shown to the user with the reason.
2. **Pick**: the best cleanser and moisturizer for the skin type, plus sunscreen every morning.
3. **Treat**: choose treatments for the detected concerns, strongest concern first. The budget sets the number of treatments (low 1, medium 2, high 3). Sensitive skin gets at most one strong active.
4. **Conflicts**: never put two conflicting ingredients in the same routine (e.g. retinol with vitamin C, BHA or benzoyl peroxide), and never the same strong active twice.
5. **Order and explain**: cleanse → treat → moisturize → protect, with a reason and safety tips for each step.
6. **LLM rewording** (`explainer.py`): if `SKINCARE_LLM_API_KEY` is set, the explanations are reworded by the LLM in simpler language; the LLM never chooses ingredients. Without a key, or if the API fails, the template text is shown (NFR-08).

**Other user features**: progress comparison of any two analyses (`GET /api/history/compare`), 1–5 star feedback on each routine (`POST /api/feedback`), profile name and password change, password reset by one-time link (`POST /api/auth/forgot-password` → link valid 2 hours; emailed when SMTP is configured, otherwise shown to the administrator on the "Password resets" page).

**Administrator**: ingredient knowledge base, users, feedback with rating summary, model report (CNN accuracy + fairness per Fitzpatrick type once trained, plus a live self-test of the engine on 12 sample profiles), password-reset hand-over, contact messages, newsletter, change log.

**Validation.** Pydantic rejects wrong input automatically: an unknown allergy, a weak password, or an ingredient with no concern returns **422** with a clear message.

---

## 7. Technology stack (same as the proposal)

| Layer | Technology | Used for |
|---|---|---|
| Languages | **Python 3.11**, **JavaScript (JSX)**, **SQL**, HTML / CSS | backend + AI · frontend · database |
| Frontend | **React 18**, react-icons, own client-side router, hand-written CSS | 10-page website + user and admin dashboards |
| Backend | **FastAPI** + Uvicorn server, Pydantic validation | REST API |
| Database | **PostgreSQL 16** via psycopg 3 (SQLite demo mode) | users, questionnaires, analyses, routines, ingredients |
| Security | bcrypt, JWT (PyJWT), role-based access | login, passwords, admin pages |
| Image processing | **OpenCV**, NumPy | quality check, face crop, 224×224 |
| AI model | **TensorFlow / Keras**, MobileNetV2 / EfficientNet (transfer learning) | skin type + concerns (training script in `ml/`) |
| LLM | any OpenAI-compatible chat API (optional) | rewords the explanations; off by default |
| Tools | VS Code, Google Colab / Jupyter, Postman, Git / GitHub, Figma | coding, training, API testing, version control, UI design |
| Hosting | **GitHub** (code), **Render** (web service), **Neon** (cloud PostgreSQL) | live website |

Styling: the proposal lists Tailwind CSS. The website uses its own hand-written CSS file (`frontend/src/styles.css`) because the design is custom. Fonts (Bricolage Grotesque, Instrument Sans, Nothing You Could Do) are open-source (SIL Open Font License) and are served from the project itself; their licence files are in `backend/app/static/assets/fonts`.

## 8. Troubleshooting (local)
- **"python is not recognized"**: reinstall Python and tick "Add Python to PATH", then restart the computer.
- **Port 8000 already in use**: run `uvicorn app.main:app --reload --port 8001` and open http://127.0.0.1:8001
- **Face not found**: use a clear, front-facing photo in good light with the face filling most of the frame.
- **"password authentication failed" / "connection refused"**: check the password in `database_url.txt` and that the PostgreSQL service is running (Windows: Services → postgresql-x64-16). Delete `database_url.txt` to fall back to SQLite demo mode.
- **Forgot the admin password**: re-create the database (or delete `backend/skincare.db` in demo mode). The admin is recreated as `admin@skincare.local` / `Admin@123`.
- **Online (Render / Neon) problems**: see the troubleshooting table in `DEPLOYMENT.md`.

*Cosmetic guidance only. Not a medical diagnosis.*
