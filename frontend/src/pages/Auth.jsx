// Log in (users and the administrator share it), Sign up, Forgot password and Reset password (FR-01, FR-02, FR-03).
import { useEffect, useMemo, useState } from "react";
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
        {queryParam("reset") && <div className="alert alert-success">Password changed. Log in with your new password.</div>}
        {error && <div className="alert alert-error">{error}</div>}
        <label htmlFor="l-email">Email<input id="l-email" type="email" autoComplete="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required /></label>
        <label htmlFor="l-pw">Password<Password id="l-pw" value={form.password} autoComplete="current-password" onChange={(e) => setForm({ ...form, password: e.target.value })} /></label>
        <p className="small" style={{ marginTop: -6 }}><Link to="/forgot-password">Forgot your password?</Link></p>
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


// ---------------- FR-03 forgot / reset password ----------------
export function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(e) {
    e.preventDefault(); setError(""); setBusy(true);
    try { setMsg((await api("/api/auth/forgot-password", { method: "POST", body: { email } })).message); }
    catch (err) { setError(err.message); } finally { setBusy(false); }
  }
  return (
    <Shell pic="auth-login" c="" title="Locked out? It happens."
      stickers={[["link valid 2 hours", "yellow", -6, { right: "8%", top: "36%" }], ["one-time use", "pink", 5, { right: "14%", bottom: "20%" }]]}>
      <form className="auth-form" onSubmit={submit}>
        <h1 className="h2">Reset your password</h1>
        <p className="grey">Enter the email of your account. We prepare a one-time reset link that is valid for 2 hours.</p>
        {msg && <div className="alert alert-success">{msg}</div>}
        {error && <div className="alert alert-error">{error}</div>}
        <label htmlFor="f-email">Email<input id="f-email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} required /></label>
        <button className="btn btn-blue btn-lg btn-block" disabled={busy || !!msg}>{busy ? "Sending..." : <>Send reset link <LuArrowRight /></>}</button>
        <p className="small grey">No email arrived? Ask the administrator through the <Link to="/contact">contact page</Link>; the link is also shown on the admin dashboard.</p>
        <p className="small"><Link to="/login">Back to log in</Link></p>
      </form>
    </Shell>
  );
}

export function ResetPasswordPage() {
  const token = queryParam("token") || "";
  const [valid, setValid] = useState(null);
  const [form, setForm] = useState({ password: "", confirm: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const score = useMemo(() => RULES.filter(([, t]) => t(form.password)).length, [form.password]);
  useEffect(() => {
    if (!token) { setValid(false); return; }
    api(`/api/auth/reset-password/check?token=${encodeURIComponent(token)}`).then((r) => setValid(r.valid)).catch(() => setValid(false));
  }, [token]);
  async function submit(e) {
    e.preventDefault(); setError("");
    if (form.password !== form.confirm) return setError("The two passwords do not match.");
    setBusy(true);
    try { await api("/api/auth/reset-password", { method: "POST", body: { token, password: form.password } }); navigate("/login?reset=1"); }
    catch (err) { setError(err.message); } finally { setBusy(false); }
  }
  return (
    <Shell pic="auth-register" c="c-pink" title="Choose a new password."
      stickers={[["8+ characters", "yellow", -8, { right: "10%", top: "34%" }], ["a letter and a number", "white", 6, { right: "8%", bottom: "24%" }]]}>
      <form className="auth-form" onSubmit={submit}>
        <h1 className="h2">New password</h1>
        {valid === null && <p className="grey">Checking your link...</p>}
        {valid === false && (
          <>
            <div className="alert alert-error">This reset link is invalid, already used or older than 2 hours.</div>
            <p><Link to="/forgot-password" className="btn btn-blue">Request a new link</Link></p>
          </>
        )}
        {valid && (
          <>
            {error && <div className="alert alert-error">{error}</div>}
            <label htmlFor="n-pw">New password<Password id="n-pw" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} autoComplete="new-password" minLength={8} /></label>
            {form.password && <div className="strength"><div><i className={["", "s1", "s2x", "s3x", "s4"][score]} style={{ width: `${score * 25}%` }} /></div><span>{["", "Weak", "Fair", "Good", "Strong"][score]}</span></div>}
            <ul className="rules">{RULES.map(([l, t]) => <li key={l} className={t(form.password) ? "ok" : ""}><LuCheck /> {l}</li>)}</ul>
            <label htmlFor="n-pw2">Confirm new password<Password id="n-pw2" value={form.confirm} onChange={(e) => setForm({ ...form, confirm: e.target.value })} autoComplete="new-password" minLength={8} /></label>
            <button className="btn btn-blue btn-lg btn-block" disabled={busy}>{busy ? "Saving..." : <>Save new password <LuArrowRight /></>}</button>
          </>
        )}
      </form>
    </Shell>
  );
}
