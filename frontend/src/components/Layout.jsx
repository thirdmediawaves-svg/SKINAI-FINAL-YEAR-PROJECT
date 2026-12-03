// Navbar (floating pill), full-screen mobile menu and footer.
import { useEffect, useState } from "react";
import { LuArrowRight, LuLayoutDashboard, LuLogOut, LuMenu, LuX, LuSend } from "react-icons/lu";
import { api, session } from "../api.js";
import { Link, navigate, usePath } from "../router.jsx";

export const NAV = [
  ["/how-it-works", "How it works"], ["/features", "Features"], ["/ingredients", "Ingredients"], ["/skin-guide", "Skin guide"],
  ["/pricing", "Pricing"], ["/about", "About"], ["/faq", "FAQ"], ["/contact", "Contact"],
];

export function Logo() {
  return (
    <Link to="/" className="logo" aria-label="SkinAI home">
      <svg viewBox="0 0 40 40" aria-hidden="true">
        <path d="M20 3C28 11 34 18 34 25a14 14 0 0 1-28 0C6 18 12 11 20 3Z" fill="#ffd23f" stroke="#15163a" strokeWidth="2.6" strokeLinejoin="round" />
        <path d="M14 24q2 2 4 0M22 24q2 2 4 0M16 29q4 3.4 8 0" fill="none" stroke="#15163a" strokeWidth="2.2" strokeLinecap="round" />
        <circle cx="12.5" cy="28" r="2.2" fill="#ff5c4d" opacity=".6" /><circle cx="27.5" cy="28" r="2.2" fill="#ff5c4d" opacity=".6" />
      </svg>
      <span>skinai</span>
    </Link>
  );
}

export function Navbar({ user, onLogout }) {
  const path = usePath();
  const [open, setOpen] = useState(false);
  useEffect(() => setOpen(false), [path]);
  useEffect(() => { document.body.style.overflow = open ? "hidden" : ""; return () => { document.body.style.overflow = ""; }; }, [open]);
  const home = user ? (user.role === "admin" ? "/admin" : "/dashboard") : null;
  const on = (to) => (path === to || path.startsWith(`${to}/`) ? "on" : "");
  return (
    <>
      <header className="nav">
        <div className="nav-bar">
          <Logo />
          <nav className="nav-links" aria-label="Main">{NAV.map(([to, t]) => <Link key={to} to={to} className={on(to)}>{t}</Link>)}</nav>
          <div className="nav-act">
            {user ? (
              <>
                <Link to={home} className="btn btn-blue btn-sm"><LuLayoutDashboard /> {user.role === "admin" ? "Admin" : "Dashboard"}</Link>
                <button className="x" onClick={onLogout} title="Log out" aria-label="Log out"><LuLogOut /></button>
              </>
            ) : (
              <>
                <Link to="/login" className="txt">Log in</Link>
                <Link to="/register" className="btn btn-blue btn-sm">Get started <LuArrowRight /></Link>
              </>
            )}
          </div>
          <button className="burger" onClick={() => setOpen(!open)} aria-label={open ? "Close menu" : "Open menu"}>{open ? <LuX /> : <LuMenu />}</button>
        </div>
      </header>
      {open && (
        <div className="menu">
          <Link to="/" className="big">Home</Link>
          {NAV.map(([to, t]) => <Link key={to} to={to} className="big">{t}</Link>)}
          <div className="row">
            {user ? (
              <>
                <Link to={home} className="btn btn-yellow">Dashboard</Link>
                <button className="btn" onClick={onLogout}>Log out</button>
              </>
            ) : (
              <>
                <Link to="/register" className="btn btn-yellow">Get started</Link>
                <Link to="/login" className="btn">Log in</Link>
              </>
            )}
          </div>
        </div>
      )}
    </>
  );
}

function Newsletter() {
  const [email, setEmail] = useState("");
  const [msg, setMsg] = useState(null);
  async function submit(e) {
    e.preventDefault();
    try { setMsg({ ok: true, text: (await api("/api/public/newsletter", { method: "POST", body: { email } })).message }); setEmail(""); }
    catch (err) { setMsg({ ok: false, text: err.message }); }
  }
  return (
    <form onSubmit={submit}>
      <label htmlFor="nl-email" style={{ marginBottom: 0 }}>One skincare tip a month. No spam.</label>
      <div className="nl">
        <input id="nl-email" type="email" placeholder="you@example.com" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <button className="btn btn-yellow" aria-label="Subscribe"><LuSend /></button>
      </div>
      {msg && <p className="small" style={{ color: msg.ok ? "#b8ebd2" : "#ffb8cc", margin: "10px 0 0" }}>{msg.text}</p>}
    </form>
  );
}

export function Footer() {
  return (
    <footer className="foot">
      <div className="wrap">
        <div className="foot-grid">
          <div className="stack">
            <Logo />
            <p style={{ maxWidth: 340, opacity: .85, margin: 0 }}>A skincare advisor that reads your selfie and your answers, then explains every step it recommends. No brand pays to be on it.</p>
            <Newsletter />
          </div>
          <div>
            <h4>Product</h4>
            <Link to="/how-it-works">How it works</Link><Link to="/features">Features</Link><Link to="/ingredients">Ingredient library</Link><Link to="/pricing">Pricing</Link>
          </div>
          <div>
            <h4>Learn</h4>
            <Link to="/skin-guide">Skin guide</Link><Link to="/faq">FAQ</Link><Link to="/about">About the project</Link><Link to="/contact">Contact</Link>
          </div>
          <div>
            <h4>The project</h4>
            <p className="small" style={{ opacity: .85 }}>Final Year Project, BS Software Engineering.<br />Department of Computer Science,<br />The University of Faisalabad.</p>
            <Link to="/privacy">Privacy and terms</Link>
          </div>
        </div>
        <div className="foot-word" aria-hidden="true">skinai</div>
        <div className="foot-bot">
          <span>© {new Date().getFullYear()} SkinAI. Built by Noor Fatima, Rimsha Liaqat and Ali Akbar.</span>
          <span>Cosmetic guidance only. Not a medical diagnosis.</span>
        </div>
      </div>
    </footer>
  );
}

export function useLogout(setUser) {
  return () => { session.clear(); setUser(null); navigate("/"); };
}
