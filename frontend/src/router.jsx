// Tiny client-side router (no extra library): real URLs like /features, back/forward buttons work.
// Preview mode (window.SKINAI_PREVIEW, used only by the single-file preview build) keeps the route in the URL hash.
import { useEffect, useState } from "react";

const HASH = typeof window !== "undefined" && !!window.SKINAI_PREVIEW;

// Preview: "/skin-guide/routine-order" <-> "#skin-guide--routine-order"; the query string is kept in memory.
let previewSearch = "";
const toHash = (path) => (path === "/" ? "home" : path.slice(1).replace(/\//g, "--"));
const fromHash = () => {
  const h = window.location.hash.slice(1);
  return !h || h === "home" ? "/" : `/${h.replace(/--/g, "/")}`;
};

function current() {
  if (!HASH) return { path: window.location.pathname, search: window.location.search };
  return { path: fromHash(), search: previewSearch };
}

export function navigate(to) {
  const now = current();
  if (to !== now.path + now.search) {
    if (HASH) {
      const [path, search = ""] = to.split("?");
      previewSearch = search ? `?${search}` : "";
      window.location.hash = toHash(path);
    } else {
      window.history.pushState({}, "", to);
    }
    window.dispatchEvent(new Event("navigate"));
  }
  window.scrollTo({ top: 0 });
}

export function usePath() {
  const [path, setPath] = useState(current().path);
  useEffect(() => {
    const update = () => setPath(current().path);
    window.addEventListener("popstate", update);
    window.addEventListener("hashchange", update);
    window.addEventListener("navigate", update);
    update();                       // catches a redirect that fired before this listener was attached
    return () => {
      window.removeEventListener("popstate", update);
      window.removeEventListener("hashchange", update);
      window.removeEventListener("navigate", update);
    };
  }, []);
  return path;
}

export function queryParam(name) {
  return new URLSearchParams(current().search).get(name);
}

export function Link({ to, children, className = "", onClick, ...rest }) {
  return (
    <a href={HASH ? `#${toHash(to.split("?")[0])}` : to} className={className} {...rest}
      onClick={(e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
        e.preventDefault();
        onClick?.(e);
        navigate(to);
      }}>
      {children}
    </a>
  );
}
