// How it works: the eight steps between a selfie and a routine.
import { useState } from "react";
import { LuShieldCheck, LuBaby, LuFlaskConical, LuTriangleAlert, LuStethoscope, LuSun, LuMoon, LuMonitorSmartphone, LuServer, LuDatabase, LuBrain, LuDroplets, LuFlame, LuContrast } from "react-icons/lu";
import { Accordion, Band, BigCTA, Go, Head, Marquee, Note, Pic, Sticker } from "../components/kit.jsx";
import { Link } from "../router.jsx";

const STEPS = [
  ["phone-signup", "Create an account", "Name, email and a password with at least 8 characters. The password is hashed with bcrypt before it is stored, so nobody can read it, including the administrator. Three wrong attempts lock the account for 15 minutes.", ["bcrypt", "JWT token", "role-based login"]],
  ["phone-quiz", "Answer the questionnaire", "Ten quick questions: how your skin feels by midday, breakouts, dry patches, dark spots, sensitivity, allergies, pregnancy, climate, sun exposure and budget. You can change your answers whenever your skin changes.", ["10 questions", "about 2 minutes"]],
  ["how-privacy", "Say yes, then take a selfie", "Nothing happens to a photo until you tick the consent box. If you would rather not share one, skip it. The questionnaire on its own still produces a routine.", ["consent first", "JPG or PNG, up to 8 MB"]],
  ["feat-photo", "The photo gets inspected", "Before any analysis, OpenCV runs four checks: is the image large enough, is the light between too dark and too bright, is it sharp, and is there a face that fills enough of the frame. A photo that fails comes back with a tip to fix it.", ["size 200 px or more", "brightness 60 to 215", "sharpness score 60 or more", "face 6% of frame or more"]],
  ["how-crop", "Your face is cropped and resized", "The face area is cut out with a small margin and resized to 224 by 224 pixels. That is the exact input size the MobileNetV2 model expects, so every photo reaches the model in the same shape.", ["224 x 224 px", "MobileNetV2 input"]],
  ["feat-analysis", "Skin type and concerns are scored", "Your answers and the image measurements are combined into one skin type and three concern scores: breakouts, dryness and pigmentation. Each comes with a confidence level, and a concern counts as found at 50% or more.", ["4 skin types", "3 concerns", "confidence shown"]],
  ["how-filter", "Unsafe options are filtered out", "The engine removes every ingredient that matches one of your allergies, takes retinol out during pregnancy, limits sensitive skin to one strong active, and keeps ingredients that clash away from each other.", ["allergy rule", "pregnancy rule", "clash rule"]],
  ["how-routine", "The routine is written", "Cleanse, treat, moisturize and protect, in that order, for morning and night. Every step carries a reason. The result is saved to your history so you can compare later.", ["AM and PM", "reason on every step", "saved to history"]],
];

function Mixer() {
  const [photo, setPhoto] = useState(true);
  return (
    <div className="box">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h3 className="h3">How the answer is weighed</h3>
        <span className="tog"><span>With a photo</span><button className={photo ? "on" : ""} onClick={() => setPhoto(!photo)} aria-label="Toggle photo"><i /></button></span>
      </div>
      <div className="meter mt-s" style={{ height: 54 }}>
        <i className="c-yellow" style={{ width: photo ? "70%" : "100%", transition: "width .35s", display: "grid", placeItems: "center", fontWeight: 700, fontStyle: "normal" }}>Your answers {photo ? "70%" : "100%"}</i>
        {photo && <i className="c-pink" style={{ width: "30%", borderRight: 0, display: "grid", placeItems: "center", fontWeight: 700, fontStyle: "normal" }}>Photo 30%</i>}
      </div>
      <p className="small mt-s" style={{ marginBottom: 0 }}>{photo ? "In this version your answers carry most of the weight and the photo adjusts them. When the trained CNN model is added in the next phase, it takes over the photo part." : "No photo, no problem. The questionnaire alone decides, and the result says so."}</p>
    </div>
  );
}

export default function HowItWorks() {
  return (
    <>
      <Band first c="yellow" tiles>
        <div className="hero-grid">
          <div>
            <Sticker c="white" r={-3}>No black boxes on this page</Sticker>
            <h1 className="h1 mt-s">Eight things happen between your selfie and your routine.</h1>
            <p className="lead">Here is each one, in order, including the numbers the system uses to decide. If your teacher asks how it works, this page is the answer.</p>
            <div className="row"><Go to="/register" lg>Try it on your own skin</Go><Link to="/features" className="btn btn-lg">Play with the live demo</Link></div>
          </div>
          <div className="collage">
            <Pic name="phone-selfie" shape="arch" float="a" className="co-a" alt="Phone showing a selfie scan" />
            <Pic name="how-engine" float="b" r={6} className="co-b" alt="Gears turning answers into a routine" />
            <Pic name="how-routine" float="c" r={-4} className="co-c" alt="Four numbered products" />
            <Sticker c="pink" r={-8} float="c" big style={{ left: "0%", bottom: "8%", zIndex: 5 }}>about 5 minutes</Sticker>
            <Note style={{ right: "4%", top: "40%", zIndex: 5 }} flip>the engine</Note>
          </div>
        </div>
      </Band>

      <Marquee c="ink" items={["sign up", "questionnaire", "consent", "photo check", "crop to 224", "skin analysis", "safety filter", "routine"]} />

      <Band>
        <Head title="The whole journey, step by step" lead="Steps 1 to 3 are yours. Steps 4 to 8 run on the server in a few seconds." />
        <div className="zig">
          {STEPS.map(([pic, t, d, chips], i) => (
            <div key={t} className="zig-row">
              <Pic name={pic} ratio={i % 2 ? "r-wide" : "r-tall"} r={i % 2 ? 3 : -3} float={["a", "b", "c"][i % 3]} alt={t} />
              <div>
                <div className="zig-n"><span className="num">{i + 1}</span>{i < 3 ? "You do this" : "The system does this"}</div>
                <h3 className="h2" style={{ fontSize: "clamp(30px,3.5vw,50px)" }}>{t}</h3>
                <p className="lead mt-s">{d}</p>
                <div className="row mt-s">{chips.map((c) => <span key={c} className="chip">{c}</span>)}</div>
              </div>
            </div>
          ))}
        </div>
      </Band>

      <Band c="sky">
        <Head title="What a good selfie looks like" lead="The photo check is strict on purpose. A wrong reading is worse than a retake." />
        <div className="quad">
          {[["selfie-good", "Accepted", "mint", "Face a window, hold the phone at arm's length, look straight ahead."],
            ["selfie-dark", "Too dark", "coral", "Move toward a window or switch on a light in front of you, not behind."],
            ["selfie-blur", "Too blurry", "coral", "Hold still, wipe the lens and let the camera focus before you tap."],
            ["selfie-far", "Too far away", "coral", "Your face should fill most of the frame. Step closer."]].map(([p, v, c, tip], i) => (
            <article key={p} className="pcard hov">
              <Pic name={p} ratio="r-sq" alt={`Selfie example: ${v}`}><Sticker c={c} r={-4} className="cap">{v}</Sticker></Pic>
              <div className="pcard-b"><p>{tip}</p></div>
            </article>
          ))}
        </div>
        <div className="pair mt-l">
          <div className="box c-yellow">
            <h3 className="h3">Before you take it</h3>
            <ul className="ticks mt-s"><li>Remove glasses and push hair off your forehead</li><li>No filters and no beauty mode</li><li>Clean, dry skin with no makeup gives the fairest reading</li><li>Daylight beats a tube light every time</li></ul>
          </div>
          <div className="box">
            <h3 className="h3">What is not checked</h3>
            <ul className="nos mt-s"><li>Who you are. There is no face recognition.</li><li>Your age or gender</li><li>Anything outside the face crop</li></ul>
          </div>
        </div>
      </Band>

      <Band c="lilac">
        <div className="duo top">
          <div>
            <h2 className="h2">Two inputs, one skin profile.</h2>
            <p className="lead mt-s">You know how your skin behaves over a week. A photo knows what it looks like right now. The profile uses both.</p>
            <div className="mt-m"><Mixer /></div>
          </div>
          <div className="stack">
            {[[LuDroplets, "Shine", "Bright, low-colour pixels on the face suggest oil on the surface.", "sky"], [LuFlame, "Redness", "A shift toward red in the skin tone points to breakouts or irritation.", "pink"], [LuContrast, "Uneven tone", "A wide spread of light and dark areas can mean pigmentation.", "yellow"]].map(([Icon, t, d, c]) => (
              <div key={t} className="box hov row" style={{ flexWrap: "nowrap", alignItems: "flex-start", gap: 18 }}>
                <span className={`ico c-${c}`}><Icon /></span>
                <div><h3 className="h3">{t}</h3><p style={{ margin: "6px 0 0" }}>{d}</p></div>
              </div>
            ))}
            <p className="small">These are the three measurements taken from the photo in the current version.</p>
          </div>
        </div>
      </Band>

      <Band c="pink">
        <Head title="Five rules the engine is not allowed to break" />
        <div className="bento">
          {[[LuShieldCheck, "The allergy rule", "If an ingredient carries a tag that matches one of your allergies, it is removed, and the routine lists what was removed.", "s3 c-white"],
            [LuBaby, "The pregnancy rule", "Pregnant or breastfeeding? Retinol is excluded, and you are told to confirm every product with your doctor.", "s3 c-yellow"],
            [LuFlaskConical, "The clash rule", "Two ingredients on each other's conflict list never land in the same morning or night. The same strong active is never used twice.", "s2 c-mint"],
            [LuTriangleAlert, "The sensitive skin rule", "Sensitive skin gets one strong active at most. The rest of the routine stays gentle.", "s2 c-white"],
            [LuStethoscope, "The referral rule", "When breakouts score very high, the routine adds a note to see a dermatologist.", "s2 c-sky"]].map(([Icon, t, d, cls]) => (
            <div key={t} className={`cell ${cls}`}><span className="ico c-white"><Icon /></span><h3 className="h3">{t}</h3><p>{d}</p></div>
          ))}
        </div>
      </Band>

      <Band c="mint">
        <Head title="Why the order never changes" lead="Thin before thick, strong actives at night, and sunscreen as the last thing you put on in the morning." />
        <div className="pair">
          <div className="pcard">
            <Pic name="scene-am" ratio="r-land" alt="Morning window with sunscreen" />
            <div className="pcard-b">
              <h3 className="h3"><LuSun /> Morning</h3>
              <div className="label" style={{ boxShadow: "none" }}><div className="label-sec"><ol><li><div><b>Cleanse</b><span>Remove the oil your skin made overnight.</span></div></li><li><div><b>Treat</b><span>A gentle active, such as niacinamide or vitamin C.</span></div></li><li><div><b>Moisturize</b><span>Keep the barrier comfortable all day.</span></div></li><li><div><b>Protect</b><span>SPF 30 or higher. Always last.</span></div></li></ol></div></div>
            </div>
          </div>
          <div className="pcard">
            <Pic name="scene-pm" ratio="r-land" alt="Night window with a serum" />
            <div className="pcard-b">
              <h3 className="h3"><LuMoon /> Night</h3>
              <div className="label" style={{ boxShadow: "none" }}><div className="label-sec"><ol><li><div><b>Cleanse</b><span>Take off sunscreen, sweat and dust.</span></div></li><li><div><b>Treat</b><span>Stronger actives, such as retinol or salicylic acid, work here.</span></div></li><li><div><b>Moisturize</b><span>A richer layer if your skin is dry.</span></div></li></ol></div></div>
            </div>
          </div>
        </div>
      </Band>

      <Band c="cobalt" tiles>
        <div className="duo">
          <div>
            <h2 className="h2">Four layers do the work.</h2>
            <p className="lead mt-s">A standard three-layer web application, plus the model that reads the photo.</p>
            <div className="stack mt-m">
              {[[LuMonitorSmartphone, "In your browser", "A React web app. It works on a phone and on a laptop."], [LuServer, "On the server", "Python and FastAPI: the photo checks, the scoring and the routine engine."], [LuDatabase, "In the database", "PostgreSQL stores accounts, answers, results and the ingredient knowledge base."], [LuBrain, "The model", "A CNN trained with transfer learning (MobileNetV2 or EfficientNet). Training is the next project phase."]].map(([Icon, t, d]) => (
                <div key={t} className="box tight row" style={{ flexWrap: "nowrap", alignItems: "flex-start", gap: 16 }}><span className="ico"><Icon /></span><div><h3 className="h4">{t}</h3><p className="small" style={{ margin: "4px 0 0" }}>{d}</p></div></div>
              ))}
            </div>
          </div>
          <div className="rel">
            <Pic name="about-proto" ratio="r-sq" r={3} float="a" alt="A laptop with code and a phone showing the app" />
            <Sticker c="yellow" r={-8} float="b" big style={{ position: "absolute", left: -16, top: 30 }}>answers in seconds</Sticker>
          </div>
        </div>
      </Band>

      <Band>
        <div className="duo top">
          <div><h2 className="h2">Things people ask about the process</h2><Pic name="faq-help" ratio="r-sq" r={-3} float="c" className="mt-l" alt="Two chat bubbles" /></div>
          <Accordion items={[
            ["Is the photo analysis real AI?", "The photo is really measured: lighting, sharpness, a face check, and three colour measurements. The trained CNN classifier is the next development phase, and the result page says which method was used."],
            ["Why do my answers count more than the photo?", "One photo shows one moment in one light. Your answers describe weeks. Until the trained model is validated, the questionnaire is the more reliable input, so it gets 70% of the weight."],
            ["How long does the analysis take?", "A few seconds. Most of the five minutes is you answering the questionnaire."],
            ["Can I redo it?", "Yes. Change your answers or upload a new selfie whenever you like. Each result is saved to your history with its date."],
            ["What if the system is not sure?", "Every result shows a confidence level. Low confidence is displayed as low, not hidden."],
          ]} />
        </div>
      </Band>

      <BigCTA title="You have read the manual. Now run it." />
    </>
  );
}
