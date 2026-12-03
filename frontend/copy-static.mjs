// Copies the page, the stylesheet and the favicon next to the built app.js, into backend/app/static
// (the folder FastAPI serves). Fonts already live in backend/app/static/assets/fonts, and the pictures
// are drawn by backend/app/pictures.py when the server starts.
import { copyFileSync, mkdirSync } from "node:fs";
const out = "../backend/app/static";
mkdirSync(`${out}/assets`, { recursive: true });
copyFileSync("index.html", `${out}/index.html`);
copyFileSync("public/favicon.svg", `${out}/favicon.svg`);
copyFileSync("src/styles.css", `${out}/assets/app.css`);
console.log("static files copied to backend/app/static");
