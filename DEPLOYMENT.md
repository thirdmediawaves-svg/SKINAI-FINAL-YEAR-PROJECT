# Make SkinAI live: GitHub → Neon → Render

This is the same pattern you used before: the code goes on **GitHub**, the database is on **Neon** (free PostgreSQL in the cloud), and **Render** runs the website and gives you a public link like `https://skinai.onrender.com`.

You need three free accounts: github.com, neon.tech and render.com. Total time: about 20–30 minutes.

> **Never upload `backend/database_url.txt`** (it holds your password). It is already listed in `.gitignore`.

---

## Step 1: Put the code on GitHub

**Option A: upload in the browser (what you did last time)**

1. Unzip `SkinAI_Website_Final.zip` on your laptop.
2. On github.com click **+ → New repository**. Name: `skinai`. Choose **Public** or **Private**. Do **not** tick "Add a README". Click **Create repository**.
3. On the empty repository page click **uploading an existing file**.
4. Open the unzipped `skinai-website` folder, select **everything inside it** (`backend`, `frontend`, `ml`, `render.yaml`, `README.md`, …) and drag it into the browser. GitHub keeps the folder structure. The project has fewer than 100 files, so it fits in one upload.
5. Scroll down and click **Commit changes**.
6. Check that you can see `render.yaml` and the `backend` folder at the top level of the repository, and that `backend/app/static/assets/app.js` exists (this is the built website).

**Option B: Git on the command line**

```bash
cd skinai-website
git init
git add .
git commit -m "SkinAI website"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/skinai.git
git push -u origin main
```

---

## Step 2: Create the database on Neon

1. Log in at **neon.tech** → **New Project**. Name: `skinai`. Region: pick the one closest to your Render region (for example *AWS Europe (Frankfurt)* or *AWS US East*). Postgres version 16 or 17 is fine.
2. When the project opens, click **Connect** (or *Connection details*).
3. Copy the **connection string**. It looks like this:

```
postgresql://neondb_owner:AbC123xyz@ep-cool-name-123456.eu-central-1.aws.neon.tech/neondb?sslmode=require
```

4. Keep it somewhere safe for Step 3. It must end with `?sslmode=require` (Neon adds this for you).

You do **not** need to create any tables. SkinAI creates all tables, the admin account and the 24 ingredients automatically the first time it starts.

---

## Step 3: Run the website on Render

1. Log in at **render.com** (sign in with GitHub, it's easiest) → **New + → Web Service**.
2. Connect your GitHub account if asked, then choose the **skinai** repository.
3. Fill in the settings exactly:

| Setting | Value |
|---|---|
| Name | `skinai` (this becomes `skinai.onrender.com`; pick another if taken) |
| Language / Runtime | **Python 3** |
| Branch | `main` |
| Root Directory | *(leave empty)* |
| Build Command | `pip install -r backend/requirements.txt` |
| Start Command | `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Instance Type | **Free** |

4. Open **Environment Variables** (Advanced) and add:

| Key | Value |
|---|---|
| `DATABASE_URL` | your Neon connection string from Step 2 |
| `SKINCARE_JWT_SECRET` | any long random text, e.g. `skinai-2026-k8Pq2xLm9vRt4Zw7` |
| `SKINCARE_ADMIN_PASSWORD` | a new strong admin password (instead of the demo `Admin@123`) |
| `PYTHON_VERSION` | `3.11.9` |

Optional variables (the site works without them):

| Key | What it switches on |
|---|---|
| `SKINCARE_LLM_API_KEY` (+ `SKINCARE_LLM_BASE_URL`, `SKINCARE_LLM_MODEL`) | LLM rewording of the routine explanations (FR-15). Any OpenAI-compatible chat API works; default model `gpt-4o-mini`. Without a key the built-in explanations are shown. |
| `SKINCARE_SMTP_HOST`, `SKINCARE_SMTP_PORT`, `SKINCARE_SMTP_USER`, `SKINCARE_SMTP_PASSWORD`, `SKINCARE_SMTP_FROM` | Emailing of password-reset links (FR-03). Without SMTP, the administrator hands the link to the user from the admin dashboard → **Password resets**. |
| `SKINCARE_PUBLIC_URL` | The address used inside reset links. Render fills this automatically (`RENDER_EXTERNAL_URL`). |

5. Click **Create Web Service**. The first build takes 3–6 minutes. Watch the log; it ends with `Uvicorn running on http://0.0.0.0:10000` and **Your service is live**.
6. Open your link, e.g. `https://skinai.onrender.com`.

*Shortcut:* instead of steps 1–4 you can use **New + → Blueprint** and select the repository. Render reads `render.yaml` and only asks you for `DATABASE_URL` and `SKINCARE_ADMIN_PASSWORD`.

---

## Step 4: Check that it works

1. Open `https://YOUR-APP.onrender.com/api/health`. You should see:
   `{"status":"ok","database":"PostgreSQL"}`
   If it says *SQLite (demo mode)*, the `DATABASE_URL` variable is missing or misspelled.
2. Open the home page, click **Get started**, create an account and log in.
3. Log in as admin: `admin@skincare.local` with the password you set in `SKINCARE_ADMIN_PASSWORD`.
4. In Neon open **Tables**: you will see `users`, `ingredients`, `contact_messages`, etc. filling up.

---

## Updating the website later

- **Changed Python code (backend):** upload the changed files to GitHub (or `git push`). Render redeploys automatically in a few minutes.
- **Changed React code (frontend/src):** first rebuild on your laptop, then upload. The build needs Node.js once:

```bash
cd frontend
npm install
npm run build        # writes backend/app/static/assets/app.js and app.css
```

Then upload the `backend/app/static` folder together with your changes.

---

## Good to know (free plans)

- **Pictures are not in the repository.** The server draws all 87 of them into `backend/app/static/assets/img` each time it starts, which takes under a second.

- **Render Free sleeps** after 15 minutes without visitors. The next visit takes about 30–60 seconds to wake up. Open the site a minute before you present it to the panel.
- **Uploaded selfies are temporary on Render Free** (the disk is reset when the service restarts or redeploys). Accounts, answers, analyses and routines are safe because they are stored in Neon. This is fine for a demo; a paid Render disk or cloud storage would be needed for a real product.
- **Neon Free** pauses the database when idle and wakes it automatically on the next request.

---

## Where SkinAI is deployed right now (done on 2 December 2026)

| Part | Where | Name |
|---|---|---|
| Code | GitHub | `thirdmediawaves-svg/SKINAI-FINAL-YEAR-PROJECT` (public) |
| Website | Render, free web service, Singapore | `skinai-final-year-project` → https://skinai-final-year-project.onrender.com |
| Database | Neon, free PostgreSQL, Singapore | project `SKINAI FINAL YEAR PROJECT`, database `neondb` |

Admin login: `admin@skincare.local`. The password is the value of `SKINCARE_ADMIN_PASSWORD` on the Render service's **Environment** page (click the eye icon to show it, or the copy icon to copy it).

A Render free database named `skinai-final-year-project-db` was created during setup and is **not used**. It expires by itself after 30 days; nothing depends on it.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Build fails: `No matching distribution` | Set `PYTHON_VERSION` = `3.11.9` and redeploy (**Manual Deploy → Clear build cache & deploy**). |
| Log says `connection ... failed` or `password authentication failed` | Copy the Neon connection string again, paste it into `DATABASE_URL` with no spaces or quotes, keep `?sslmode=require`. |
| `/api/health` says SQLite | `DATABASE_URL` is not set on Render. Add it under **Environment** and save (Render redeploys). |
| Home page is blank / 404 for `/assets/app.js` | `backend/app/static` was not uploaded to GitHub. Upload that folder. |
| Page loads but pictures are missing | The pictures are drawn when the server starts. Open the Render **Logs** and look for a line starting with `Pictures were not generated`, then redeploy. |
| `ModuleNotFoundError: app` | Start command must begin with `cd backend &&`. |
| Admin login fails on Render | The admin account is created once, on the very first start, with the `SKINCARE_ADMIN_PASSWORD` set at that moment. Changing the variable later does not change it; log in with the first password. |
| Locked account (423) | 3 wrong passwords lock it for 15 minutes. Wait and try again. |
