// Features: live engine demo, feature tour, safety modes, roadmap.
import { useEffect, useState } from "react";
import {
  LuSun, LuMoon, LuShieldCheck, LuBaby, LuWallet, LuTriangleAlert, LuStethoscope, LuLock, LuTrash2, LuUsers, LuCode, LuCloudSun, LuScale,
  LuMessageSquareText, LuHistory, LuKeyRound, LuMail, LuSmartphone, LuListChecks, LuRefreshCw, LuCheck,
} from "react-icons/lu";
import { api } from "../api.js";
import { Band, BigCTA, Go, Head, Marquee, Pic, Sticker, Tabs } from "../components/kit.jsx";
import { Link } from "../router.jsx";
import { CompareTable } from "./Home.jsx";

const ALLERGIES = [["fragrance", "Fragrance"], ["salicylates", "Salicylates"], ["essential_oils", "Essential oils"], ["sulfates", "Sulfates"], ["benzoyl_peroxide", "Benzoyl peroxide"], ["nut_oils", "Nut oils"]];
const CONCERNS = [["acne", "Breakouts"], ["dryness", "Dryness"], ["pigmentation", "Dark spots"]];
const STEP = { cleanser: "Cleanse", treatment: "Treat", moisturizer: "Moisturize", sunscreen: "Protect" };

// Runs the real recommendation engine on the server with a made-up profile. Nothing is saved.
export function EngineDemo() {
  const [f, setF] = useState({ skin_type: "combination", concerns: ["acne"], allergies: ["fragrance"], sensitive: false, pregnant: false, budget: "medium" });
  const [res, setRes] = useState(null);
  const [err, setErr] = useState("");
  const flip = (k, v) => setF((p) => ({ ...p, [k]: p[k].includes(v) ? p[k].filter((x) => x !== v) : [...p[k], v] }));
  useEffect(() => {
    let live = true;
    api("/api/public/demo-routine", { method: "POST", body: f }).then((r) => { if (live) { setRes(r); setErr(""); } }).catch((e) => live && setErr(e.message));
    return () => { live = false; };
  }, [f]);
  const Col = ({ title, icon, steps }) => (
    <div className="label-sec">
      <div className="label-t">{icon} {title}</div>
      <ol>{steps.map((s) => <li key={s.name}><div><b>{STEP[s.step]}: {s.name}</b><span>{s.explanation}</span></div></li>)}</ol>
    </div>
  );
  return (
    <div className="duo top" id="demo">
      <div className="box stack">
        <div>
          <div className="h4">Skin type</div>
          <div className="row mt-s">{["oily", "dry", "combination", "normal"].map((t) => <button key={t} className={`tab ${f.skin_type === t ? "on" : ""}`} onClick={() => setF({ ...f, skin_type: t })}>{t}</button>)}</div>
        </div>
        <div>
          <div className="h4">Concerns found</div>
          <div className="checks mt-s">{CONCERNS.map(([k, l]) => <label key={k} className={`check ${f.concerns.includes(k) ? "selected" : ""}`}><input type="checkbox" checked={f.concerns.includes(k)} onChange={() => flip("concerns", k)} />{l}</label>)}</div>
        </div>
        <div>
          <div className="h4">Allergies</div>
          <div className="checks mt-s">{ALLERGIES.map(([k, l]) => <label key={k} className={`check ${f.allergies.includes(k) ? "selected" : ""}`}><input type="checkbox" checked={f.allergies.includes(k)} onChange={() => flip("allergies", k)} />{l}</label>)}</div>
        </div>
        <div className="row" style={{ gap: 26 }}>
          <span className="tog"><button className={f.sensitive ? "on" : ""} onClick={() => setF({ ...f, sensitive: !f.sensitive })} aria-label="Sensitive skin"><i /></button><span>Sensitive skin</span></span>
          <span className="tog"><button className={f.pregnant ? "on" : ""} onClick={() => setF({ ...f, pregnant: !f.pregnant })} aria-label="Pregnant or breastfeeding"><i /></button><span>Pregnant</span></span>
        </div>
        <div>
          <div className="h4">Budget</div>
          <div className="row mt-s">{["low", "medium", "high"].map((b) => <button key={b} className={`tab ${f.budget === b ? "on" : ""}`} onClick={() => setF({ ...f, budget: b })}>{b}</button>)}</div>
        </div>
        <p className="small grey" style={{ margin: 0 }}>This panel sends your choices to the same engine that builds real routines. Nothing here is stored.</p>
      </div>
      <div className="label">
        <div className="label-h"><span>Live result</span><span className="chip c-yellow"><LuRefreshCw /> updates as you click</span></div>
        {err && <div className="label-sec"><div className="alert alert-error">{err}</div></div>}
        {!res && !err && <div className="label-sec">Asking the engine...</div>}
        {res && (
          <>
            <Col title="Directions (morning)" icon={<LuSun />} steps={res.AM} />
            <Col title="Directions (night)" icon={<LuMoon />} steps={res.PM} />
            {res.excluded.length > 0 && (
              <div className="label-sec" style={{ background: "#ffe2de" }}>
                <div className="label-t">Removed for your safety ({res.excluded.length})</div>
                <p className="small" style={{ margin: 0 }}>{res.excluded.map((e) => `${e.name} (${e.reason})`).join("; ")}</p>
              </div>
            )}
            <div className="label-sec"><div className="label-t">Warnings</div><ul className="small" style={{ margin: 0, paddingLeft: 18 }}>{res.notes.map((n) => <li key={n}>{n}</li>)}</ul></div>
            <div className="label-foot"><span>{res.AM.length + res.PM.length} steps</span><span>Targets: {res.targets.join(", ") || "general care"}</span></div>
          </>
        )}
      </div>
    </div>
  );
}

const TOUR = [
  ["feat-analysis", "It reads your skin, then shows its working", "You get one skin type out of four and three concern scores, each drawn as a bar with a percentage. If the system is only 55% sure, the bar says 55%.", ["Oily, dry, normal or combination", "Breakouts, dryness and pigmentation", "Confidence on every result"]],
  ["feat-photo", "A bad photo gets a tip, not a guess", "Dark room, shaky hand, face in the corner: the photo check catches all three and tells you exactly what to change before trying again.", ["Light, sharpness, size and face checks", "A specific tip for each failure", "Or skip the photo completely"]],
  ["feat-allergy", "Your allergies are remembered once", "Tick what you react to in the questionnaire. From then on, any ingredient carrying that tag is taken out, and the routine lists it under “removed for your safety”.", ["8 allergy groups", "Removed items are always shown", "Change them any time"]],
  ["feat-conflict", "It stops ingredients from fighting", "Each ingredient in the knowledge base lists what it should not be mixed with. The engine separates clashing actives into morning and night, or keeps the better one.", ["Conflict list on every ingredient", "No doubling of the same strong active", "Strong actives go to the night"]],
  ["feat-explain", "Every step says why it is there", "Each line of the routine names what the ingredient does and which of your concerns it was picked for. Strong actives come with a how-to-start tip.", ["Plain-language reason", "Patch test and start-slow tips", "Sunscreen reminder with actives"]],
  ["feat-history", "It keeps your skin's diary", "Every analysis and routine is saved with its date. Come back in winter, run it again and compare with summer.", ["All past results in one place", "Delete photos any time", "Delete the whole account in one click"]],
];

const SMALL = [
  [LuKeyRound, "One login, two roles", "Users and the admin sign in on the same page and land on different dashboards."], [LuLock, "Locked after 3 tries", "Three wrong passwords lock an account for 15 minutes."],
  [LuCloudSun, "Climate aware", "Hot and humid or cold and dry changes the textures you get."], [LuScale, "Budget aware", "Low, medium or high sets the number of treatment steps."],
  [LuTrash2, "Delete everything", "Photos or the whole account, gone when you say so."], [LuUsers, "Admin controls", "Activate or deactivate accounts, with every change logged."],
  [LuListChecks, "Editable knowledge base", "The admin can add, edit and remove ingredients without touching code."], [LuMail, "Contact inbox", "Messages from the contact page land in the admin dashboard."],
  [LuSmartphone, "Phone friendly", "Every screen works at phone width."], [LuCode, "Documented API", "Every endpoint is listed and testable at /docs."],
  [LuMessageSquareText, "Honest disclaimers", "Cosmetic guidance only, stated on every routine."], [LuHistory, "Change log", "Every admin edit is recorded with a time and a name."],
];

export default function Features() {
  return (
    <>
      <Band first c="lilac" tiles>
        <div className="hero-grid">
          <div>
            <Sticker c="yellow" r={-3}>Try it below, no account needed</Sticker>
            <h1 className="h1 mt-s">A skincare advisor that has to explain itself.</h1>
            <p className="lead">Analysis, safety checks and a routine with a reason on every line. Scroll down one screen and you can push the engine's buttons yourself.</p>
            <div className="row"><a href="#demo" className="btn btn-blue btn-lg" onClick={(e) => { e.preventDefault(); document.getElementById("demo")?.scrollIntoView({ behavior: "smooth", block: "center" }); }}>Play with the engine</a><Go to="/register" c="yellow" lg>Get my own routine</Go></div>
          </div>
          <div className="collage">
            <Pic name="feat-hero" float="a" r={-3} className="co-a" style={{}} alt="A phone surrounded by a shield, a heart and a drop" />
            <Pic name="feat-safe" float="b" r={6} className="co-b" alt="A heart with a shield" />
            <Pic name="feat-budget" float="c" r={-5} className="co-c" alt="Coins next to skincare bottles" />
            <Sticker c="mint" r={8} float="b" big style={{ left: "2%", bottom: "6%", zIndex: 5 }}>16 features</Sticker>
          </div>
        </div>
      </Band>

      <Marquee c="yellow" items={["skin analysis", "photo gate", "allergy filter", "clash check", "pregnancy mode", "budget levels", "history", "admin dashboard"]} />

      <Band c="yellow">
        <Head title="Go on, change something." lead="Switch on a fragrance allergy. Tick pregnant. Drop the budget to low. Watch the routine rewrite itself." />
        <EngineDemo />
      </Band>

      <Band>
        <Head title="The six things it does best" />
        <div className="zig">
          {TOUR.map(([pic, t, d, pts], i) => (
            <div key={t} className="zig-row">
              <Pic name={pic} ratio="r-wide" r={i % 2 ? 3 : -3} float={["a", "b", "c"][i % 3]} alt={t} />
              <div>
                <h3 className="h2" style={{ fontSize: "clamp(30px,3.5vw,50px)" }}>{t}</h3>
                <p className="lead mt-s">{d}</p>
                <ul className="ticks mt-s">{pts.map((p) => <li key={p}>{p}</li>)}</ul>
              </div>
            </div>
          ))}
        </div>
      </Band>

      <Band c="pink">
        <Head title="Safety modes that switch on by themselves" lead="You answer the questionnaire honestly. The engine takes care of the rest." />
        <div className="bento">
          <div className="cell withpic s4 c-white">
            <div className="stack"><span className="ico c-pink"><LuBaby /></span><h3 className="h3">Pregnancy and breastfeeding</h3><p>Retinol is removed from the options before the routine is built, and the result reminds you to check each product with your doctor.</p></div>
            <Pic name="feat-safe" ratio="r-wide" alt="A heart protected by a shield" />
          </div>
          <div className="cell s2 c-yellow"><span className="ico c-white"><LuTriangleAlert /></span><h3 className="h3">Sensitive skin</h3><p>One strong active at most. Everything else in the routine stays in the gentle group.</p></div>
          <div className="cell s2 c-mint"><span className="ico c-white"><LuStethoscope /></span><h3 className="h3">See-a-doctor note</h3><p>Very high breakout scores add a line recommending a dermatologist. An app should know its limits.</p></div>
          <div className="cell withpic s4 c-sky">
            <Pic name="feat-budget" ratio="r-wide" alt="Coins and bottles" />
            <div className="stack"><span className="ico c-white"><LuWallet /></span><h3 className="h3">Budget levels</h3><p>Low gives one treatment step, medium two, high three. Cleanser, moisturizer and sunscreen are never cut.</p></div>
          </div>
        </div>
      </Band>

      <Band c="cobalt" tiles>
        <Head title="Two dashboards behind one login" lead="The system checks your role when you sign in and opens the right one." />
        <div className="pair">
          <article className="pcard">
            <Pic name="phone-history" ratio="r-land" alt="The user dashboard on a phone" />
            <div className="pcard-b"><h3 className="h3">For you</h3><ul className="ticks"><li>Questionnaire you can update</li><li>Selfie upload with quality check</li><li>Skin profile and routine</li><li>History and privacy controls</li></ul></div>
          </article>
          <article className="pcard">
            <Pic name="feat-admin" ratio="r-land" alt="The admin dashboard on a laptop" />
            <div className="pcard-b"><h3 className="h3">For the administrator</h3><ul className="ticks"><li>Add, edit and delete ingredients</li><li>Activate or deactivate user accounts</li><li>Read contact messages and newsletter sign-ups</li><li>A change log of every edit</li></ul></div>
          </article>
        </div>
      </Band>

      <Band tiles>
        <Head title="And the small print, which is actually good news" />
        <div className="quad">
          {SMALL.map(([Icon, t, d], i) => (
            <div key={t} className="box hov tight"><span className={`ico c-${["yellow", "pink", "mint", "sky", "lilac", "peach"][i % 6]}`}><Icon /></span><h3 className="h4 mt-s">{t}</h3><p className="small" style={{ margin: "6px 0 0" }}>{d}</p></div>
          ))}
        </div>
      </Band>

      <Band c="mint">
        <Head title="What is built, and what is next" lead="We would rather show you an honest roadmap than a longer feature list." />
        <div className="trio">
          {[["Working now", "yellow", ["Sign up, role-based login, password reset", "Questionnaire and photo quality check", "Rule-based routine engine with safety rules", "Progress comparison between analyses", "Ratings and feedback", "Admin: ingredients, users, feedback, model report"], "phone-routine"],
            ["Ready, waiting for data", "pink", ["CNN training script (MobileNetV2 transfer learning)", "Accuracy and fairness report per Fitzpatrick type", "AI-reworded explanations: switched on with an API key"], "about-model"],
            ["Later", "sky", ["Progress photos side by side", "Routine reminders", "Urdu language", "Native mobile app"], "price-premium"]].map(([t, c, items, pic], i) => (
            <article key={t} className="pcard">
              <Pic name={pic} ratio="r-land" alt="" />
              <div className="pcard-b"><span className={`sticker c-${c}`} style={{ alignSelf: "flex-start" }}>{t}</span><ul className="ticks">{items.map((x) => <li key={x}>{x}</li>)}</ul></div>
            </article>
          ))}
        </div>
      </Band>

      <Band c="peach">
        <div className="duo top">
          <div><h2 className="h2">How that compares with the alternatives.</h2><p className="lead mt-s">Short version: the others cannot see your face, and they are not checking your allergies.</p><div className="row mt-m"><Go to="/how-it-works" c="ink">See how it works</Go></div></div>
          <CompareTable />
        </div>
      </Band>

      <BigCTA title="Enough reading. Meet your skin." />
    </>
  );
}
