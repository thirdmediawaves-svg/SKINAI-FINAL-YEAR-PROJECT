// User side: UC-03 questionnaire, UC-04 selfie analysis, UC-05 routine, UC-06 history + progress comparison,
// UC-07 privacy, UC-08 feedback, account settings (FR-18).
import { useEffect, useState } from "react";
import { api, session } from "../api.js";
import { navigate } from "../router.jsx";
import { Alert, Bar, Button, Card, Choice, LABELS, formatDate } from "../components/ui.jsx";

const STEPS = [
  ["questionnaire", "1. Questionnaire"],
  ["analysis", "2. Skin analysis"],
  ["routine", "3. My routine"],
  ["history", "History & progress"],
  ["account", "Account"],
  ["privacy", "Privacy"],
];

export default function UserDashboard({ user }) {
  const [tab, setTab] = useState("questionnaire");
  const [answers, setAnswers] = useState(null);
  const [profile, setProfile] = useState(null);

  useEffect(() => {
    api("/api/questionnaire").then((r) => {
      setAnswers(r.answers);
      if (r.answers) setTab("analysis");
    });
  }, []);

  return (
    <div className="page">
      <div className="dash-hero">
        <div>
          <span className="eyebrow">My dashboard</span>
          <h1>Hello, {user.name.split(" ")[0]}</h1>
          <p className="muted">Follow the three steps to get your personalized routine.</p>
        </div>
        <div className="dash-progress">
          {["Questionnaire", "Analysis", "Routine"].map((s, i) => (
            <span key={s} className={(i === 0 && answers) || (i === 1 && profile) ? "done" : ""}>{i + 1}. {s}</span>
          ))}
        </div>
      </div>
      <nav className="steps">
        {STEPS.map(([key, label]) => (
          <button key={key} className={tab === key ? "active" : ""} onClick={() => setTab(key)}>{label}</button>
        ))}
      </nav>
      {tab === "questionnaire" && <Questionnaire initial={answers} onSaved={(a) => { setAnswers(a); setTab("analysis"); }} />}
      {tab === "analysis" && <Analysis hasAnswers={!!answers} onDone={(p) => setProfile(p)} goRoutine={() => setTab("routine")} goQuestionnaire={() => setTab("questionnaire")} />}
      {tab === "routine" && <Routine profile={profile} />}
      {tab === "history" && <History />}
      {tab === "account" && <Account user={user} />}
      {tab === "privacy" && <Privacy />}
    </div>
  );
}

// ---------------- UC-03 ----------------
const EMPTY = { skin_feel: "", breakouts: "", dry_patches: "", dark_spots: "", sensitive: false, allergies: [],
  pregnant: false, climate: "hot_humid", sun_exposure: "medium", budget: "medium" };

function Questionnaire({ initial, onSaved }) {
  const [a, setA] = useState(initial || EMPTY);
  const [allergyOptions, setAllergyOptions] = useState({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => { api("/api/options").then((r) => setAllergyOptions(r.allergies)); }, []);
  useEffect(() => { if (initial) setA(initial); }, [initial]);
  const set = (k) => (v) => setA({ ...a, [k]: v });
  const toggleAllergy = (k) => setA({ ...a, allergies: a.allergies.includes(k) ? a.allergies.filter((x) => x !== k) : [...a.allergies, k] });

  async function save() {
    setError("");
    if (!a.skin_feel || !a.breakouts || !a.dry_patches || !a.dark_spots) { setError("Please answer all questions marked with *."); return; }
    setBusy(true);
    try { const r = await api("/api/questionnaire", { method: "PUT", body: a }); onSaved(r.answers); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }

  return (
    <Card title="Skin questionnaire" subtitle="Your answers guide the analysis and keep the routine safe for you.">
      <div className="q">
        <h3>How does your skin feel by midday? *</h3>
        <Choice name="feel" value={a.skin_feel} onChange={set("skin_feel")} options={[
          ["oily_all_over", "Shiny / oily all over"], ["oily_tzone", "Oily only on forehead, nose, chin"],
          ["tight_dry", "Tight or dry"], ["comfortable", "Comfortable, balanced"]]} />
      </div>
      <div className="q">
        <h3>How often do you get pimples or breakouts? *</h3>
        <Choice name="breakouts" value={a.breakouts} onChange={set("breakouts")} options={[["never", "Rarely / never"], ["sometimes", "Sometimes"], ["often", "Often"]]} />
      </div>
      <div className="q">
        <h3>Do you get dry or flaky patches? *</h3>
        <Choice name="dry" value={a.dry_patches} onChange={set("dry_patches")} options={[["never", "Rarely / never"], ["sometimes", "Sometimes"], ["often", "Often"]]} />
      </div>
      <div className="q">
        <h3>Do you have dark spots or uneven skin tone? *</h3>
        <Choice name="spots" value={a.dark_spots} onChange={set("dark_spots")} options={[["none", "None"], ["some", "A few"], ["many", "Many"]]} />
      </div>
      <div className="q">
        <h3>Allergies or ingredients to avoid</h3>
        <div className="checks">
          {Object.entries(allergyOptions).map(([k, label]) => (
            <label key={k} className={`check ${a.allergies.includes(k) ? "selected" : ""}`}>
              <input type="checkbox" checked={a.allergies.includes(k)} onChange={() => toggleAllergy(k)} />{label}
            </label>
          ))}
        </div>
      </div>
      <div className="q two">
        <label className="check-line"><input type="checkbox" checked={a.sensitive} onChange={(e) => set("sensitive")(e.target.checked)} /> My skin is sensitive (stings or turns red easily)</label>
        <label className="check-line"><input type="checkbox" checked={a.pregnant} onChange={(e) => set("pregnant")(e.target.checked)} /> I am pregnant or breastfeeding</label>
      </div>
      <div className="q grid3">
        <div><h3>Climate</h3><Choice name="climate" value={a.climate} onChange={set("climate")} options={[["hot_humid", "Hot & humid"], ["hot_dry", "Hot & dry"], ["moderate", "Moderate"], ["cold", "Cold"]]} /></div>
        <div><h3>Daily sun exposure</h3><Choice name="sun" value={a.sun_exposure} onChange={set("sun_exposure")} options={[["low", "Low"], ["medium", "Medium"], ["high", "High"]]} /></div>
        <div><h3>Budget</h3><Choice name="budget" value={a.budget} onChange={set("budget")} options={[["low", "Low (1 treatment)"], ["medium", "Medium (2)"], ["high", "High (3)"]]} /></div>
      </div>
      <Alert kind="error">{error}</Alert>
      <Button busy={busy} onClick={save}>Save and continue</Button>
    </Card>
  );
}

// ---------------- UC-04 ----------------
function Analysis({ hasAnswers, onDone, goRoutine, goQuestionnaire }) {
  const [consent, setConsent] = useState(false);
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (!hasAnswers) {
    return <Card title="Skin analysis"><Alert>Please complete the questionnaire first.</Alert><Button onClick={goQuestionnaire}>Go to questionnaire</Button></Card>;
  }

  function choose(e) {
    const f = e.target.files[0];
    setFile(f || null); setResult(null);
    setPreview(f ? URL.createObjectURL(f) : "");
  }

  async function run(useConsent) {
    setError(""); setBusy(true); setResult(null);
    const form = new FormData();
    form.append("consent", useConsent ? "true" : "false");
    if (useConsent && file) form.append("photo", file);
    try {
      const r = await api("/api/analysis", { method: "POST", form });
      setResult(r);
      if (r.accepted) onDone(r.profile);
    } catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }

  const p = result?.accepted ? result.profile : null;
  return (
    <div className="grid2">
      <Card title="Upload a selfie" subtitle="Front-facing, good light, no filters or heavy makeup.">
        <label className="check-line consent">
          <input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} />
          I agree that my photo is processed for skin analysis. I can delete my photos at any time.
        </label>
        <input type="file" accept="image/jpeg,image/png" onChange={choose} disabled={!consent} />
        {preview && <img className="preview" src={preview} alt="Selected selfie" />}
        <div className="row">
          <Button busy={busy} disabled={!consent || !file} onClick={() => run(true)}>Analyze my skin</Button>
          <Button variant="ghost" busy={busy} onClick={() => run(false)}>Continue without a photo</Button>
        </div>
        <Alert kind="error">{error}</Alert>
        {result?.quality && (
          <div className="checks-list">
            <h3>Photo quality check</h3>
            {result.quality.checks.map((c) => (
              <div key={c.name} className={`qc ${c.passed ? "ok" : "bad"}`}>
                <span>{c.passed ? "✓" : "✗"}</span><b>{c.name}</b><span className="muted">{c.message}</span>
              </div>
            ))}
            {result.quality.tips.map((t) => <Alert key={t} kind="warn">{t}</Alert>)}
          </div>
        )}
      </Card>

      <Card title="Your skin profile" subtitle={p ? p.method : "Results appear here after the analysis."}>
        {p ? (
          <>
            <div className="skin-type">Skin type: <b>{LABELS[p.skin_type]}</b></div>
            <h3>Skin type confidence</h3>
            {Object.entries(p.skin_type_confidence).map(([k, v]) => <Bar key={k} label={LABELS[k]} value={v} accent={k === p.skin_type} />)}
            <h3>Concerns</h3>
            {Object.entries(p.concerns).map(([k, v]) => <Bar key={k} label={`${LABELS[k]}${v.detected ? " ●" : ""}`} value={v.confidence} accent={v.detected} />)}
            <p className="tiny muted">● = detected (50% or more)</p>
            <Button onClick={goRoutine}>Get my routine →</Button>
          </>
        ) : <div className="empty">No analysis yet</div>}
      </Card>
    </div>
  );
}

// ---------------- UC-05 ----------------
function RoutineColumn({ title, steps }) {
  return (
    <div className="routine-col">
      <h3>{title}</h3>
      {steps.map((s, i) => (
        <div key={s.name} className="step">
          <div className="step-num">{i + 1}</div>
          <div>
            <span className={`tag tag-${s.step}`}>{LABELS[s.step]}</span>
            <h4>{s.name}</h4>
            <p>{s.explanation}</p>
            {s.tips.map((t) => <p key={t} className="tip">{t}</p>)}
          </div>
        </div>
      ))}
    </div>
  );
}

// ---------------- UC-08 feedback (FR-19) ----------------
export function Rating({ routineId, initial, onRated }) {
  const [rating, setRating] = useState(initial || 0);
  const [hover, setHover] = useState(0);
  const [comment, setComment] = useState("");
  const [done, setDone] = useState(!!initial);
  const [error, setError] = useState("");
  async function send() {
    if (!rating) { setError("Choose a number of stars first."); return; }
    setError("");
    try { await api("/api/feedback", { method: "POST", body: { routine_id: routineId, rating, comment } }); setDone(true); onRated?.(rating); }
    catch (e) { setError(e.message); }
  }
  return (
    <div className="rating">
      <h3>{done ? "Thanks for your feedback" : "Was this routine helpful?"}</h3>
      <div className="stars" role="radiogroup" aria-label="Rate this routine">
        {[1, 2, 3, 4, 5].map((n) => (
          <button key={n} type="button" className={n <= (hover || rating) ? "on" : ""} aria-label={`${n} star${n > 1 ? "s" : ""}`}
            onMouseEnter={() => setHover(n)} onMouseLeave={() => setHover(0)} onClick={() => { setRating(n); setDone(false); }}>★</button>
        ))}
        <span className="muted">{["", "Not useful", "Could be better", "Okay", "Helpful", "Excellent"][hover || rating]}</span>
      </div>
      {!done && (
        <>
          <textarea rows={2} maxLength={500} placeholder="Optional: what should be better?" value={comment} onChange={(e) => setComment(e.target.value)} />
          <Alert kind="error">{error}</Alert>
          <Button variant="ghost" onClick={send}>Send feedback</Button>
        </>
      )}
    </div>
  );
}

function Routine() {
  const [data, setData] = useState(null);
  const [routineId, setRoutineId] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function generate() {
    setError(""); setBusy(true);
    try { const r = await api("/api/routine", { method: "POST" }); setData(r.routine); setRoutineId(r.routine_id); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }

  return (
    <Card title="My routine" subtitle="Built from your latest analysis, with allergens and unsafe combinations removed."
      actions={<Button busy={busy} onClick={generate}>{data ? "Regenerate" : "Generate my routine"}</Button>}>
      <Alert kind="error">{error}</Alert>
      {!data && !error && <div className="empty">Press "Generate my routine" to build it from your latest skin analysis.</div>}
      {data && (
        <>
          <p className="muted">Targets: {data.targets.join(", ") || "general skin health"} · Skin type: {LABELS[data.skin_type]}</p>
          <div className="grid2">
            <RoutineColumn title="☀ Morning (AM)" steps={data.AM} />
            <RoutineColumn title="☾ Night (PM)" steps={data.PM} />
          </div>
          {data.excluded.length > 0 && (
            <div className="excluded">
              <h3>Removed for your safety</h3>
              {data.excluded.map((x) => <div key={x.name}>✗ <b>{x.name}</b> <span className="muted">({x.reason})</span></div>)}
            </div>
          )}
          {data.notes.map((n) => <Alert key={n} kind="warn">{n}</Alert>)}
          <p className="tiny muted">Explanations: {data.explanation_source}{data.explanation_note ? ` · ${data.explanation_note}` : ""}</p>
          <Rating key={routineId} routineId={routineId} />
        </>
      )}
    </Card>
  );
}

// ---------------- UC-06 history + FR-17 progress comparison ----------------
function History() {
  const [h, setH] = useState(null);
  const [pick, setPick] = useState([]);
  const [cmp, setCmp] = useState(null);
  const [error, setError] = useState("");
  const load = () => api("/api/history").then(setH);
  useEffect(() => { load(); }, []);

  function choose(id) {
    setCmp(null);
    setPick(pick.includes(id) ? pick.filter((x) => x !== id) : [...pick.slice(-1), id]);
  }
  async function compare() {
    setError("");
    try { setCmp(await api(`/api/history/compare?first=${pick[0]}&second=${pick[1]}`)); }
    catch (e) { setError(e.message); }
  }

  if (!h) return <Card title="History"><div className="empty">Loading...</div></Card>;
  return (
    <>
      <div className="grid2">
        <Card title="Skin analyses" subtitle={h.analyses.length > 1 ? "Tick two analyses to compare your progress." : `${h.analyses.length} saved`}>
          {h.analyses.length === 0 && <div className="empty">No analyses yet</div>}
          {h.analyses.map((a) => (
            <label key={a.id} className={`hist pickable ${pick.includes(a.id) ? "picked" : ""}`}>
              {h.analyses.length > 1 && <input type="checkbox" checked={pick.includes(a.id)} onChange={() => choose(a.id)} />}
              <span>
                <b>{LABELS[a.skin_type]}</b> skin · {Object.entries(a.concerns).filter(([, v]) => v.detected).map(([k]) => LABELS[k]).join(", ") || "no major concerns"}
                <span className="tiny muted block">{formatDate(a.created_at)} · {a.has_photo ? "with photo" : "no photo"}</span>
              </span>
            </label>
          ))}
          {h.analyses.length > 1 && <div className="row-actions"><Button disabled={pick.length !== 2} onClick={compare}>Compare the two selected</Button></div>}
          <Alert kind="error">{error}</Alert>
        </Card>
        <Card title="Saved routines" subtitle={`${h.routines.length} saved`}>
          {h.routines.length === 0 && <div className="empty">No routines yet</div>}
          {h.routines.map((r) => (
            <div key={r.id} className="hist">
              <b>{r.routine.AM.length + r.routine.PM.length} steps</b> · {r.routine.targets.join(", ") || "general"}
              <span className="tiny muted block">{formatDate(r.created_at)} · {r.rating ? `rated ${"★".repeat(r.rating)}` : "not rated yet"}</span>
              {!r.rating && <Rating routineId={r.id} onRated={load} />}
            </div>
          ))}
        </Card>
      </div>
      {cmp && (
        <Card title="Progress comparison" subtitle={cmp.summary}>
          <div className="table-wrap"><table>
            <thead><tr><th>Concern</th><th>{formatDate(cmp.before.created_at)}</th><th>{formatDate(cmp.after.created_at)}</th><th>Change</th></tr></thead>
            <tbody>
              <tr><td><b>Skin type</b></td><td>{LABELS[cmp.before.skin_type]}</td><td>{LABELS[cmp.after.skin_type]}</td><td>{cmp.before.skin_type === cmp.after.skin_type ? "same" : "changed"}</td></tr>
              {cmp.concerns.map((c) => (
                <tr key={c.concern}>
                  <td>{LABELS[c.concern]}</td><td>{Math.round(c.before * 100)}%</td><td>{Math.round(c.after * 100)}%</td>
                  <td className={c.change < -0.05 ? "good" : c.change > 0.05 ? "bad" : ""}>{c.change > 0 ? "+" : ""}{Math.round(c.change * 100)} pts {c.change < -0.05 ? "better" : c.change > 0.05 ? "worse" : ""}</td>
                </tr>
              ))}
            </tbody>
          </table></div>
          <p className="tiny muted">Lower confidence on a concern means it is less visible in the newer analysis.</p>
        </Card>
      )}
    </>
  );
}

// ---------------- FR-18 account settings ----------------
function Account({ user }) {
  const [name, setName] = useState(user.name);
  const [pw, setPw] = useState({ current_password: "", new_password: "", confirm: "" });
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");
  async function saveName() {
    setMsg(""); setError("");
    try {
      const r = await api("/api/profile", { method: "PUT", body: { name } });
      session.save(session.token, r.user); setMsg(r.message);
      window.dispatchEvent(new Event("session-updated"));
    } catch (e) { setError(e.message); }
  }
  async function savePw() {
    setMsg(""); setError("");
    if (pw.new_password !== pw.confirm) { setError("The two new passwords do not match."); return; }
    try {
      const r = await api("/api/password", { method: "PUT", body: { current_password: pw.current_password, new_password: pw.new_password } });
      setMsg(r.message); setPw({ current_password: "", new_password: "", confirm: "" });
    } catch (e) { setError(e.message); }
  }
  return (
    <div className="grid2">
      <Card title="My profile" subtitle={user.email}>
        <Alert kind="success">{msg}</Alert>
        <Alert kind="error">{error}</Alert>
        <label className="field">Display name<input value={name} onChange={(e) => setName(e.target.value)} minLength={2} maxLength={60} /></label>
        <Button onClick={saveName} disabled={name.trim().length < 2 || name === user.name}>Save name</Button>
      </Card>
      <Card title="Change password" subtitle="At least 8 characters with a letter and a number.">
        <label className="field">Current password<input type="password" autoComplete="current-password" value={pw.current_password} onChange={(e) => setPw({ ...pw, current_password: e.target.value })} /></label>
        <label className="field">New password<input type="password" autoComplete="new-password" value={pw.new_password} onChange={(e) => setPw({ ...pw, new_password: e.target.value })} /></label>
        <label className="field">Confirm new password<input type="password" autoComplete="new-password" value={pw.confirm} onChange={(e) => setPw({ ...pw, confirm: e.target.value })} /></label>
        <Button onClick={savePw} disabled={!pw.current_password || pw.new_password.length < 8}>Change password</Button>
      </Card>
    </div>
  );
}

// ---------------- UC-07 ----------------
function Privacy() {
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);
  async function del() {
    if (!window.confirm("Delete all your uploaded photos permanently?")) return;
    setBusy(true);
    try { setMsg((await api("/api/photos", { method: "DELETE" })).message); }
    finally { setBusy(false); }
  }
  async function delAccount() {
    if (!window.confirm("Delete your account, routines, history and photos permanently? This cannot be undone.")) return;
    await api("/api/account", { method: "DELETE" });
    session.clear();
    window.dispatchEvent(new Event("session-expired"));
    navigate("/?deleted=1");
  }
  return (
    <Card title="Privacy & photos" subtitle="Your photos are used only for skin analysis and only with your consent.">
      <Alert kind="success">{msg}</Alert>
      <ul className="check-list">
        <li>Photos are processed only after you tick the consent box.</li>
        <li>Your routine and skin profile are visible only to you.</li>
        <li>You can delete your photos or your whole account at any time.</li>
      </ul>
      <div className="row-actions">
        <Button variant="ghost" busy={busy} onClick={del}>Delete all my photos</Button>
        <Button variant="danger" onClick={delAccount}>Delete my account</Button>
      </div>
    </Card>
  );
}
