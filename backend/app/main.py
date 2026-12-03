"""Entry point.

Local:   uvicorn app.main:app --reload              (inside the backend folder)
Render:  uvicorn app.main:app --host 0.0.0.0 --port $PORT

Serves the REST API under /api and the built React website (all pages) from app/static.
API documentation is generated automatically at /docs
"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .database import database_name, init_db
from .routers import admin, auth, public, user

STATIC_DIR = Path(__file__).resolve().parent / "static"

init_db()   # create tables, default admin and ingredient knowledge base on first start

try:        # draw the website's pictures (SVG) so they do not have to be stored in the repository
    from .pictures import write_pictures
    write_pictures(STATIC_DIR / "assets" / "img")
except Exception as exc:          # the site still works without pictures
    print("Pictures were not generated:", exc)

app = FastAPI(
    title="SkinAI - AI-Powered Personalized Skincare Recommendation System",
    description="FYP project, Department of Computer Science, The University of Faisalabad",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(admin.router)
app.include_router(public.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "database": database_name()}


app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")


@app.get("/{full_path:path}")
def website(full_path: str):
    """Single-page app: every non-API URL (/, /features, /dashboard ...) returns the React app,
    which then shows the right page. Unknown /api/... URLs still return a JSON 404."""
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API endpoint not found.")
    file = STATIC_DIR / full_path
    if full_path and file.is_file() and STATIC_DIR in file.resolve().parents:
        return FileResponse(file)            # e.g. /favicon.svg, /robots.txt
    return FileResponse(STATIC_DIR / "index.html")
