// Log in (users and the administrator share it) and Sign up.
import { useMemo, useState } from "react";
import { LuEye, LuEyeOff, LuArrowRight, LuArrowLeft, LuCheck, LuShieldCheck } from "react-icons/lu";
import { api, session } from "../api.js";
import { Bubbles, Pic, Sticker } from "../components/kit.jsx";
import { Logo } from "../components/Layout.jsx";
import { Link, navigate, queryParam } from "../router.jsx";

function Shell({ pic, title, c, stickers, children }) {
  return (
    <div className="auth">
      <aside className={`auth-art ${c}`}>
        <Bubbles dark={c === "c-pink"} />
        <Logo />
        <h2 className="h2">{title}</h2>
        <Pic name={pic} shape="arch" ratio="r-tall" float="a" r={-3} alt="" />
        {stickers.map(([t, col, r, pos], i) => <Sticker key={t} c={col} r={r} float={["b", "c", "a"][i]} big style={pos}>{t}</Sticker>)}
        <p className="small" style={{ marginTop: "auto", paddingTop: 24, position: "relative" }}>Cosmetic guidance only. Not a medical diagnosis.</p>
      </aside>
      <main className="auth-main">
        <div><Link to="/" className="link" style={{ fontSize: 15 }}><LuArrowLeft /> Back to the website</Link></div>
        {children}
      </main>
    </div>
  );
}

function Password({ id, value, onChange, autoComplete, minLength }) {
  const [show, setShow] = useState(false);
  return (
    <div className="pw">
      <input id={id} type={show ? "text" : "password"} value={value} onChange={onChange} required minLength={minLength} autoComplete={autoComplete} />
      <button type="button" onClick={() => setShow(!show)} aria-label={show ? "Hide password" : "Show password"}>{show ? <LuEyeOff /> : <LuEye />}</button>
    </div>
  );
}

export function LoginPage({ onLogin }) {
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const registered = queryParam("registered");
  async function submit(e) {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      const r = await api("/api/auth/login", { method: "POST", body: form });
      session.save(r.token, r.user);
      onLogin(r.user);
      navigate(r.user.role === "admin" ? "/admin" : "/dashboard");        // the role decides the dashboard
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  }
  return (
    <Shell pic="auth-login" c="" title="Good to see your face again."
      stickers={[["your routine is waiting", "yellow", -6, { right: "8%", top: "36%" }], ["history saved", "pink", 5, { right: "14%", bottom: "20%" }]]}>
      <form className="auth-form" onSubmit={submit}>
        <h1 className="h2">Log in</h1>
        <p className="grey">New here? <Link to="/register">Create a free account</Link></p>
        {registered && <div className="alert alert-success">Account created. You can log in now.</div>}
        {error && <div className="alert alert-error">{error}</div>}
        <label htmlFor="l-email">Email<input id="l-email" type="email" autoComplete="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required /></label>
        <label htmlFor="l-pw">Password<Password id="l-pw" value={form.password} autoComplete="current-password" onChange={(e) => setForm({ ...form, password: e.target.value })} /></label>
        <button className="btn btn-blue btn-lg btn-block" disabled={busy}>{busy ? "Checking..." : <>Log in <LuArrowRight /></>}</button>
        <div className="box flat tight row mt-m" style={{ flexWrap: "nowrap", alignItems: "flex-start", background: "var(--tile)" }}>
          <LuShieldCheck style={{ flexShrink: 0, fontSize: 22, marginTop: 2 }} />
          <p className="small" style={{ margin: 0 }}>Users and the administrator log in here. SkinAI checks your role and opens the right dashboard. Three wrong passwords lock the account for 15 minutes.</p>
        </div>
      </form>
    </Shell>
  );
}

const RULES = [["8 or more characters", (p) => p.length >= 8], ["A letter", (p) => /[A-Za-z]/.test(p)], ["A number", (p) => /\d/.test(p)], ["A symbol (optional)", (p) => /[^A-Za-z0-9]/.test(p)]];

export function RegisterPage() {
  const [form, setForm] = useState({ name: "", email: "", password: "", confirm: "" });
  const [agree, setAgree] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  const score = useMemo(() => RULES.filter(([, t]) => t(form.password)).length, [form.password]);
  async function submit(e) {
    e.preventDefault();
    setError("");
    if (form.password !== form.confirm) return setError("The two passwords do not match.");
    if (!agree) return setError("Please accept the privacy policy and terms to continue.");
    setBusy(true);
    try {
      await api("/api/auth/register", { method: "POST", body: { name: form.name, email: form.email, password: form.password } });
      navigate("/login?registered=1");
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  }
  return (
    <Shell pic="auth-register" c="c-pink" title="One minute here. Five to your first routine."
      stickers={[["free", "yellow", -8, { right: "10%", top: "34%" }], ["no brand deals", "white", 6, { right: "8%", bottom: "24%" }], ["delete any time", "mint", -4, { left: "40%", bottom: "13%" }]]}>
      <form className="auth-form" onSubmit={submit}>
        <h1 className="h2">Create your account</h1>
        <p className="grey">Already have one? <Link to="/login">Log in</Link></p>
        {error && <div className="alert alert-error">{error}</div>}
        <label htmlFor="r-name">Full name<input id="r-name" autoComplete="name" value={form.name} onChange={set("name")} required minLength={2} maxLength={80} /></label>
        <label htmlFor="r-email">Email<input id="r-email" type="email" autoComplete="email" value={form.email} onChange={set("email")} required /></label>
        <label htmlFor="r-pw">Password<Password id="r-pw" value={form.password} onChange={set("password")} autoComplete="new-password" minLength={8} /></label>
        {form.password && <div className="strength"><div><i className={["", "s1", "s2x", "s3x", "s4"][score]} style={{ width: `${score * 25}%` }} /></div><span>{["", "Weak", "Fair", "Good", "Strong"][score]}</span></div>}
        <ul className="rules">{RULES.map(([l, t]) => <li key={l} className={t(form.password) ? "ok" : ""}><LuCheck /> {l}</li>)}</ul>
        <label htmlFor="r-pw2">Confirm password<Password id="r-pw2" value={form.confirm} onChange={set("confirm")} autoComplete="new-password" minLength={8} /></label>
        <label className="agree" htmlFor="r-agree"><input id="r-agree" type="checkbox" checked={agree} onChange={(e) => setAgree(e.target.checked)} /><span>I agree to the <Link to="/privacy">privacy policy and terms</Link>, and I understand SkinAI gives cosmetic guidance, not medical advice.</span></label>
        <button className="btn btn-blue btn-lg btn-block" disabled={busy}>{busy ? "Creating..." : <>Create account <LuArrowRight /></>}</button>
      </form>
    </Shell>
  );
}
