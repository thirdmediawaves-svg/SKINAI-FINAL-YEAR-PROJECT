// FAQ and Contact pages.
import { useState } from "react";
import { LuSearch, LuX, LuArrowRight, LuMessageCircle, LuShieldCheck, LuBriefcase, LuLifeBuoy, LuMapPin, LuClock, LuSend, LuCircleCheck, LuMail } from "react-icons/lu";
import { api, session } from "../api.js";
import { Accordion, Band, BigCTA, Go, Head, Marquee, Note, Pic, Sticker, Tabs } from "../components/kit.jsx";
import { Link } from "../router.jsx";
import { FAQS } from "../content/faqs.js";
import { GLOSSARY } from "../content/extra.js";

const TOPICS = [["General", "phone-quiz", "What it is and who made it", "yellow"], ["Analysis", "feat-analysis", "Photos, scores and accuracy", "lilac"], ["Safety", "faq-safety", "Allergies, pregnancy, limits", "pink"], ["Privacy", "priv-hero", "Your photos and your data", "sky"], ["Account", "faq-account", "Signing up and logging in", "mint"]];

export function FAQ() {
  const [q, setQ] = useState("");
  const [cat, setCat] = useState("All");
  const term = q.trim().toLowerCase();
  const shown = FAQS.filter(([c, qq, a]) => (cat === "All" || c === cat) && (!term || qq.toLowerCase().includes(term) || a.toLowerCase().includes(term)));
  const pick = (c) => { setCat(c); setQ(""); document.getElementById("answers")?.scrollIntoView({ behavior: "smooth" }); };
  return (
    <>
      <Band first c="lilac" tiles>
        <div className="hero-grid">
          <div>
            <Sticker c="yellow" r={-3}>{FAQS.length} questions answered</Sticker>
            <h1 className="h1 mt-s">Ask away. We have probably been asked already.</h1>
            <p className="lead">Type a word, like photo, allergy or password, or pick a topic below.</p>
            <div className="search" style={{ maxWidth: 520 }}>
              <LuSearch /><input id="faq-search" placeholder="Search the questions" value={q} onChange={(e) => { setQ(e.target.value); setCat("All"); }} aria-label="Search questions" />
              {q && <button className="x" onClick={() => setQ("")} aria-label="Clear"><LuX /></button>}
              <a href="#answers" className="btn btn-blue btn-sm" onClick={(e) => { e.preventDefault(); document.getElementById("answers")?.scrollIntoView({ behavior: "smooth" }); }}>Search</a>
            </div>
          </div>
          <div className="collage">
            <Pic name="faq-hero" float="a" r={-3} className="co-a" alt="Question mark speech bubbles" />
            <Pic name="faq-help" float="b" r={6} className="co-b" alt="Chat bubbles" />
            <Pic name="notfound" shape="round" float="c" className="co-c" alt="A puzzled face" />
            <Note style={{ left: "6%", bottom: "8%", zIndex: 5 }}>good question!</Note>
          </div>
        </div>
      </Band>

      <Marquee c="yellow" items={["is it free?", "is it safe?", "what about my photos?", "is this medical advice?", "who made this?"]} />

      <Band>
        <Head title="Pick a topic" />
        <div className="shelf" style={{ overflow: "visible", flexWrap: "wrap", margin: 0, padding: 0 }}>
          {TOPICS.map(([t, pic, d, c]) => (
            <button key={t} className="pcard hov" onClick={() => pick(t)} style={{ flex: "1 1 200px", padding: 0, cursor: "pointer", textAlign: "left", font: "inherit" }}>
              <Pic name={pic} ratio="r-sq" alt="" />
              <span className="pcard-b"><span className="h3">{t}</span><span className="small grey">{d}</span><span className={`chip c-${c}`} style={{ alignSelf: "flex-start" }}>{FAQS.filter((f) => f[0] === t).length} answers</span></span>
            </button>
          ))}
        </div>
      </Band>

      <Band c="yellow" id="answers" wrap="thin">
        <Head title={term ? `Results for “${q}”` : cat === "All" ? "All the answers" : `${cat} questions`} />
        <Tabs items={["All", ...TOPICS.map((t) => t[0])].map((t) => [t, t])} value={cat} onChange={setCat} />
        <Accordion key={cat + term} items={shown.map(([, qq, a]) => [qq, a])} />
        {shown.length === 0 && <div className="empty">No question matches “{q}”. <Link to="/contact" className="link">Ask us directly</Link></div>}
      </Band>

      <Band c="sky">
        <Head title="“Why was my photo rejected?”" lead="The single most common question, so here it is with pictures." />
        <div className="quad">
          {[["selfie-dark", "Too dark", "Face a window or a lamp."], ["selfie-blur", "Too blurry", "Hold still and clean the lens."], ["selfie-far", "Too far away", "Fill the frame with your face."], ["selfie-good", "This one passes", "Even light, sharp, close."]].map(([p, t, d], i) => (
            <article key={p} className="pcard"><Pic name={p} ratio="r-sq" alt={t}><Sticker c={i === 3 ? "mint" : "coral"} r={-4} className="cap">{t}</Sticker></Pic><div className="pcard-b"><p>{d}</p></div></article>
          ))}
        </div>
      </Band>

      <Band c="mint">
        <Head title="Words we use, explained" />
        <div className="trio">{GLOSSARY.slice(0, 9).map(([t, d]) => <div key={t} className="box flat tight"><h3 className="h4">{t}</h3><p className="small" style={{ margin: "6px 0 0" }}>{d}</p></div>)}</div>
        <p className="mt-m"><Link to="/skin-guide" className="link">More in the skin guide <LuArrowRight /></Link></p>
      </Band>

      <Band c="pink">
        <div className="duo">
          <Pic name="contact-hero" ratio="r-wide" r={-3} float="a" alt="An envelope and a paper plane" />
          <div><h2 className="h2">Still stuck? Write to us.</h2><p className="lead mt-s">Messages go straight to the team's dashboard and we answer by email, usually within two working days.</p><div className="row mt-m"><Go to="/contact" c="ink" lg>Open the contact form</Go></div></div>
        </div>
      </Band>

      <BigCTA title="The best answer is seeing it work." />
    </>
  );
}

const HELP = [[LuMessageCircle, "general", "A general question", "About the app or the project.", "yellow"], [LuLifeBuoy, "support", "Help with my account", "Login, password, a locked account.", "mint"], [LuBriefcase, "partnership", "Working together", "Clinics, salons, researchers.", "sky"], [LuShieldCheck, "privacy", "A privacy request", "Access to or deletion of your data.", "pink"]];

export function Contact() {
  const user = session.user;
  const [form, setForm] = useState({ name: user?.name || "", email: user?.email || "", topic: "general", message: "" });
  const [state, setState] = useState({ busy: false, ok: "", error: "" });
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  const choose = (topic) => { setForm({ ...form, topic }); document.getElementById("form")?.scrollIntoView({ behavior: "smooth", block: "center" }); };
  async function submit(e) {
    e.preventDefault();
    setState({ busy: true, ok: "", error: "" });
    try {
      const r = await api("/api/public/contact", { method: "POST", body: form });
      setState({ busy: false, ok: r.message, error: "" });
      setForm({ ...form, message: "" });
    } catch (err) { setState({ busy: false, ok: "", error: err.message }); }
  }
  return (
    <>
      <Band first c="sky" tiles>
        <div className="hero-grid">
          <div>
            <Sticker c="yellow" r={-3}>Replies within 2 working days</Sticker>
            <h1 className="h1 mt-s">Write to the people who built it.</h1>
            <p className="lead">A question, a bug, an idea, or feedback from your own skin. Every message lands in the team's dashboard and gets an answer by email.</p>
            <div className="row"><a href="#form" className="btn btn-blue btn-lg" onClick={(e) => { e.preventDefault(); document.getElementById("form")?.scrollIntoView({ behavior: "smooth", block: "center" }); }}>Write a message</a><Go to="/faq" c="yellow" lg>Check the FAQ first</Go></div>
          </div>
          <div className="collage">
            <Pic name="contact-hero" float="a" r={-3} className="co-a" alt="An envelope with a heart and a paper plane" />
            <Pic name="contact-reply" float="b" r={6} className="co-b" alt="Two chat bubbles" />
            <Pic name="contact-clock" shape="round" float="c" className="co-c" alt="A clock" />
            <Note style={{ left: "2%", bottom: "10%", zIndex: 5 }}>we read every one</Note>
          </div>
        </div>
      </Band>

      <Marquee c="pink" items={["questions", "bug reports", "feedback", "partnerships", "privacy requests", "kind words"]} />

      <Band>
        <div className="duo top">
          <div>
            <h2 className="h2">What is it about?</h2>
            <p className="lead mt-s">Pick one and the form sets itself up.</p>
            <div className="pair mt-m">
              {HELP.map(([Icon, v, t, d, c]) => (
                <button key={v} className={`box hov tight ${form.topic === v ? `c-${c}` : ""}`} style={{ textAlign: "left", cursor: "pointer", font: "inherit" }} onClick={() => choose(v)}>
                  <span className={`ico c-${form.topic === v ? "white" : c}`}><Icon /></span><span className="h4" style={{ display: "block", marginTop: 12 }}>{t}</span><span className="small" style={{ display: "block", marginTop: 4 }}>{d}</span>
                </button>
              ))}
            </div>
            <div className="stack mt-m">
              <p className="row" style={{ margin: 0, flexWrap: "nowrap", alignItems: "flex-start" }}><LuMapPin style={{ flexShrink: 0, marginTop: 4 }} /> Department of Computer Science, The University of Faisalabad, Pakistan</p>
              <p className="row" style={{ margin: 0, flexWrap: "nowrap" }}><LuClock style={{ flexShrink: 0 }} /> Monday to Friday, during university hours</p>
              <p className="row" style={{ margin: 0, flexWrap: "nowrap" }}><LuMail style={{ flexShrink: 0 }} /> Replies come to the email you enter in the form</p>
            </div>
          </div>
          <form className="box" id="form" onSubmit={submit}>
            <h2 className="h3" style={{ fontSize: 32, marginBottom: 18 }}>Send a message</h2>
            {state.ok ? (
              <div className="center stack" style={{ padding: "30px 0", alignItems: "center" }}>
                <span className="ico round c-mint" style={{ width: 80, height: 80, fontSize: 40 }}><LuCircleCheck /></span>
                <h3 className="h3">Message sent</h3><p>{state.ok}</p>
                <button type="button" className="btn" onClick={() => setState({ busy: false, ok: "", error: "" })}>Send another</button>
              </div>
            ) : (
              <>
                {state.error && <div className="alert alert-error">{state.error}</div>}
                <div className="pair" style={{ gap: 14 }}>
                  <label htmlFor="c-name">Your name<input id="c-name" value={form.name} onChange={set("name")} required minLength={2} maxLength={80} /></label>
                  <label htmlFor="c-email">Email<input id="c-email" type="email" value={form.email} onChange={set("email")} required /></label>
                </div>
                <label htmlFor="c-topic">Topic
                  <select id="c-topic" value={form.topic} onChange={set("topic")}><option value="general">General question</option><option value="support">Account support</option><option value="feedback">Feedback</option><option value="partnership">Partnership</option><option value="privacy">Privacy request</option></select>
                </label>
                <label htmlFor="c-msg">Message<textarea id="c-msg" rows={6} value={form.message} onChange={set("message")} required minLength={10} maxLength={2000} placeholder="Tell us what happened, or what you would like to know." /></label>
                <div className="row" style={{ justifyContent: "space-between" }}><span className="small grey">{form.message.length} / 2000</span><button className="btn btn-blue" disabled={state.busy}>{state.busy ? "Sending..." : <>Send message <LuSend /></>}</button></div>
              </>
            )}
          </form>
        </div>
      </Band>

      <Band c="yellow">
        <Head title="What happens after you press send" />
        <div className="trio">
          {[["contact-inbox", "It lands in the dashboard", "Your message is saved in the database and shows up as unread in the admin's inbox."], ["contact-reply", "A team member reads it", "One of the three of us picks it up and writes back to your email address."], ["contact-clock", "You hear back", "Usually within two working days. Exam weeks can take a little longer."]].map(([p, t, d], i) => (
            <article key={t} className="pcard hov"><Pic name={p} ratio="r-sq" alt={t} /><div className="pcard-b"><span className="num">{i + 1}</span><h3 className="h3">{t}</h3><p>{d}</p></div></article>
          ))}
        </div>
      </Band>

      <Band c="mint">
        <div className="duo">
          <div className="rel"><Pic name="contact-map" ratio="r-wide" r={-2} float="a" alt="A map with a pin on a university building" /><Sticker c="coral" r={6} float="b" big style={{ position: "absolute", right: -10, top: -18 }}>Faisalabad</Sticker></div>
          <div>
            <h2 className="h2">Where the project lives</h2>
            <p className="lead mt-s">SkinAI is built at the Department of Computer Science, The University of Faisalabad. There is no office and no shop, only a lab, three laptops and a supervisor.</p>
            <div className="row mt-m"><Go to="/about" c="ink">About the team</Go></div>
          </div>
        </div>
      </Band>

      <Band c="peach">
        <div className="duo">
          <div>
            <h2 className="h2">Reporting a problem? Four details get it fixed faster.</h2>
            <div className="tl mt-m">
              {[["What you were doing", "For example: uploading a selfie, or saving the questionnaire."], ["What you expected", "And what happened instead."], ["The exact message on screen", "Copy the words of the error if there was one."], ["Phone or laptop, and which browser", "Chrome on Android, Safari on iPhone, and so on."]].map(([t, d], i) => (
                <div key={t} className="tl-i box flat tight"><span className="num">{i + 1}</span><h3 className="h4">{t}</h3><p className="small" style={{ margin: "4px 0 0" }}>{d}</p></div>
              ))}
            </div>
          </div>
          <Pic name="about-hero" ratio="r-wide" r={3} float="b" alt="A desk with a laptop and notes" />
        </div>
      </Band>

      <Band c="white">
        <Head title="Three places that may already have your answer" />
        <div className="trio">
          {[["/faq", "faq-hero", "The FAQ", "Twenty-four questions about safety, privacy, photos and accounts."], ["/how-it-works", "how-engine", "How it works", "The eight steps, with the numbers the system uses."], ["/skin-guide", "guide-hero", "The skin guide", "Six short reads on skin types, routine order and what not to mix."]].map(([to, p, t, d]) => (
            <Link key={to} to={to} className="pcard"><Pic name={p} ratio="r-land" alt="" /><div className="pcard-b"><h3 className="h3">{t}</h3><p className="grey">{d}</p><span className="link">Open <LuArrowRight /></span></div></Link>
          ))}
        </div>
      </Band>

      <Band c="lilac">
        <div className="duo top">
          <div><h2 className="h2">Before you write, these might save you a message</h2><Pic name="faq-help" ratio="r-sq" r={3} float="c" className="mt-l" alt="Chat bubbles" /></div>
          <div>
            <Accordion items={[FAQS[13], FAQS[5], FAQS[10], FAQS[21], FAQS[7]].map(([, q, a]) => [q, a])} />
            <p className="mt-m"><Link to="/faq" className="link">All questions <LuArrowRight /></Link></p>
          </div>
        </div>
      </Band>

      <BigCTA title="Or skip the message and try it." />
    </>
  );
}
