// Every picture on the website is an SVG drawn by backend/app/pictures.py when the server starts
// (served from /assets/img). To use a real photo instead, save it in backend/app/static/assets/img
// and return its file name here.
const BASE = (typeof window !== "undefined" && window.SKINAI_PREVIEW ? "" : "/") + "assets/img/";
export const img = (name) => `${BASE}${name}.svg`;
