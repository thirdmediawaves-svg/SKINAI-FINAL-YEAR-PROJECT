// User side: UC-03 questionnaire, UC-04 selfie analysis, UC-05 routine, UC-06 history, UC-07 privacy.
import { useEffect, useState } from "react";
import { api, session } from "../api.js";
import { navigate } from "../router.jsx";
import { Alert, Bar, Button, Card, Choice, LABELS, formatDate } from "../components/ui.jsx";

const STEPS = [
  ["questionnaire", "1. Questionnaire"],
  ["analysis", "2. Skin analysis"],
  ["routine", "3. My routine"],
  ["history", "History"],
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

function Routine() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function generate() {
    setError(""); setBusy(true);
    try { setData((await api("/api/routine", { method: "POST" })).routine); }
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
          <p className="tiny muted">Explanations: {data.explanation_source}</p>
        </>
      )}
    </Card>
  );
}

// ---------------- UC-06 ----------------
function History() {
  const [h, setH] = useState(null);
  useEffect(() => { api("/api/history").then(setH); }, []);
  if (!h) return <Card title="History"><div className="empty">Loading...</div></Card>;
  return (
    <div className="grid2">
      <Card title="Skin analyses" subtitle={`${h.analyses.length} saved`}>
        {h.analyses.length === 0 && <div className="empty">No analyses yet</div>}
        {h.analyses.map((a) => (
          <div key={a.id} className="hist">
            <b>{LABELS[a.skin_type]}</b> skin · {Object.entries(a.concerns).filter(([, v]) => v.detected).map(([k]) => LABELS[k]).join(", ") || "no major concerns"}
            <div className="tiny muted">{formatDate(a.created_at)} · {a.has_photo ? "with photo" : "no photo"}</div>
          </div>
        ))}
      </Card>
      <Card title="Saved routines" subtitle={`${h.routines.length} saved`}>
        {h.routines.length === 0 && <div className="empty">No routines yet</div>}
        {h.routines.map((r) => (
          <div key={r.id} className="hist">
            <b>{r.routine.AM.length + r.routine.PM.length} steps</b> · {r.routine.targets.join(", ") || "general"}
            <div className="tiny muted">{formatDate(r.created_at)}</div>
          </div>
        ))}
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
