// Home / landing page.
import { useEffect, useState } from "react";
import { LuArrowRight, LuSun, LuMoon, LuShieldCheck, LuFlaskConical, LuCamera, LuBaby, LuWallet, LuHistory, LuTriangleAlert, LuClock } from "react-icons/lu";
import { api } from "../api.js";
import { Accordion, Band, BigCTA, Bubbles, Go, Head, Marquee, No, Note, Pic, Spin, Sticker, Tabs, Yes } from "../components/kit.jsx";
import { Link, queryParam } from "../router.jsx";
import { ARTICLES } from "../content/articles.js";
import { COMPARE, FAMILIES, SKIN_TYPES, TEAM } from "../content/data.js";
import { FAQS } from "../content/faqs.js";

const ROUTINE = {
  AM: [["Cleanse", "Gentle gel cleanser", "Clears the night's oil without stripping. Suits combination skin."],
       ["Treat", "Niacinamide 5% serum", "Balances oil and calms redness. Chosen for your breakouts."],
       ["Moisturize", "Oil-free gel moisturizer", "Light hydration that will not clog pores."],
       ["Protect", "Gel sunscreen SPF 50", "Stops the sun from undoing your progress on dark marks."]],
  PM: [["Cleanse", "Gentle gel cleanser", "Takes off sunscreen, sweat and the day's dust."],
       ["Treat", "Salicylic acid 2% (BHA)", "Cleans inside the pores. Kept for the night, away from your morning steps."],
       ["Moisturize", "Ceramide barrier moisturizer", "Repairs the skin barrier while you sleep."]],
};

export function RoutineLabel() {
  const [t, setT] = useState("AM");
  return (
    <div className="duo">
      <div className="label">
        <div className="label-h">
          <span>Routine for: combination skin</span>
          <span className="switch2">
            <button className={t === "AM" ? "on" : ""} onClick={() => setT("AM")}><LuSun /> AM</button>
            <button className={t === "PM" ? "on" : ""} onClick={() => setT("PM")}><LuMoon /> PM</button>
          </span>
        </div>
        <div className="label-sec">
          <div className="label-t">Directions ({t === "AM" ? "morning" : "night"})</div>
          <ol key={t} className="pop">{ROUTINE[t].map(([s, n, why]) => <li key={s}><div><b>{s}: {n}</b><span>{why}</span></div></li>)}</ol>
        </div>
        <div className="label-sec">
          <div className="label-t">Warnings</div>
          <p className="small" style={{ margin: 0 }}>Patch test anything new for 24 hours. Start active ingredients two or three nights a week. Cosmetic guidance only, not a diagnosis.</p>
        </div>
        <div className="label-sec" style={{ background: "#ffe2de" }}>
          <div className="label-t">Removed for your safety</div>
          <p className="small" style={{ margin: 0 }}><b>Rose water toner (fragranced)</b> and <b>tea tree spot treatment</b>, because you told us about a fragrance allergy.</p>
        </div>
        <div className="label-foot"><span>Lot: TUF-BSSE-2023</span><span>Brand: none</span><span>Sponsors: none</span></div>
      </div>
      <div className="rel">
        <Pic key={t} name={t === "AM" ? "scene-am" : "scene-pm"} ratio="r-tall" float="a" r={2} className="pop" alt={t === "AM" ? "A window with the morning sun and a sunscreen bottle" : "A window at night with the moon and a serum bottle"} />
        <Sticker c={t === "AM" ? "yellow" : "lilac"} r={-6} float="b" big style={{ position: "absolute", left: -18, bottom: 40 }}>{t === "AM" ? "4 steps, sunscreen last" : "3 steps, actives at night"}</Sticker>
      </div>
    </div>
  );
}

export function SkinTypeExplorer() {
  const [id, setId] = useState("combination");
  const s = SKIN_TYPES.find((x) => x.id === id);
  return (
    <>
      <Tabs items={SKIN_TYPES.map((x) => [x.id, x.name])} value={id} onChange={setId} />
      <div className="duo" key={id}>
        <Pic name={s.pic} ratio="r-tall" shape="arch" float="a" className="pop" alt={`Illustration of a person with ${s.name.toLowerCase()} skin`} />
        <div className="stack pop">
          <h3 className="h2" style={{ fontSize: "clamp(30px,3.4vw,48px)" }}>{s.line}</h3>
          <div className="pair mt-s">
            <div className="box flat">
              <h4 className="h4">How you can tell</h4>
              <ul className="ticks mt-s">{s.signs.map((x) => <li key={x}>{x}</li>)}</ul>
            </div>
            <div className="box flat c-yellow">
              <h4 className="h4">What SkinAI builds</h4>
              <ul className="ticks mt-s">{s.plan.map((x) => <li key={x}>{x}</li>)}</ul>
            </div>
          </div>
          <p className="small">Not sure which one you are? The questionnaire and your photo decide together, and the result shows how confident the system is.</p>
        </div>
      </div>
    </>
  );
}

export function CompareTable() {
  return (
    <div className="tbl-w">
      <table className="tbl">
        <thead><tr><th></th><th className="us">SkinAI</th><th>A brand's quiz</th><th>A blog post</th></tr></thead>
        <tbody>{COMPARE.map(([f, ...v]) => <tr key={f}><td>{f}</td>{v.map((x, i) => <td key={i} className={i === 0 ? "us" : ""}>{x ? <Yes /> : <No />}</td>)}</tr>)}</tbody>
      </table>
    </div>
  );
}

export function FamilyShelf() {
  return (
    <>
      <div className="shelf">
        {FAMILIES.map((f, i) => (
          <article key={f.name} className={`pcard hov c-${f.c}`}>
            <Pic name={f.pic} ratio="r-sq" eager alt={`${f.name} illustration`} />
            <div className="pcard-b" style={{ background: "#fff" }}>
              <h3 className="h3">{f.name}</h3>
              <p>{f.does}</p>
              <p className="small grey">{f.ex}</p>
              <span className="chip"><LuClock /> {f.when}</span>
            </div>
          </article>
        ))}
      </div>
      <div className="plank" />
    </>
  );
}

export function ArticleCards({ items }) {
  return (
    <div className="trio">
      {items.map((a) => (
        <Link key={a.slug} to={`/skin-guide/${a.slug}`} className="pcard">
          <Pic name={a.cover} ratio="r-land" alt="" />
          <div className="pcard-b">
            <div className="row"><span className={`chip c-${a.c}`}>{a.tag}</span><span className="small grey">{a.minutes} min read</span></div>
            <h3 className="h3">{a.title}</h3>
            <p className="grey">{a.summary}</p>
          </div>
        </Link>
      ))}
    </div>
  );
}

export default function Home() {
  const [stats, setStats] = useState(null);
  useEffect(() => { api("/api/public/stats").then(setStats).catch(() => {}); }, []);
  const deleted = queryParam("deleted");
  return (
    <>
      <Band first tiles>
        <Bubbles dark />
        <div className="hero-grid rel">
          <div>
            {deleted && <div className="alert alert-success">Your account and data were deleted. Thank you for trying SkinAI.</div>}
            <Sticker c="pink" r={-3}>A final year project from Faisalabad</Sticker>
            <h1 className="h1 mt-s">Read your skin before you shop for it.</h1>
            <p className="lead">Take one selfie and answer ten questions. SkinAI writes you a morning and night routine and gives the reason for every step. No brand is paying to be on the list.</p>
            <div className="row">
              <Go to="/register" lg>Get my routine free</Go>
              <Link to="/features" className="btn btn-yellow btn-lg">Try the engine first</Link>
            </div>
            <div className="row mt-m">
              <span className="chip">Ingredients, not brand names</span><span className="chip">Allergy filter</span><span className="chip">Delete your data any time</span>
            </div>
          </div>
          <div className="collage">
            <Pic name="hero-scan" shape="arch" float="a" className="co-a" alt="A selfie being scanned by the app" />
            <Pic name="hero-shelf" float="b" r={5} className="co-b" alt="Skincare bottles on a shelf" />
            <Pic name="hero-texture" shape="round" float="c" className="co-c" alt="A smear of cream" />
            <Sticker c="white" r={-8} float="c" style={{ left: "-4%", top: "48%", zIndex: 5 }}>Combination skin</Sticker>
            <Sticker c="mint" r={6} float="a" style={{ right: "0%", top: "44%", zIndex: 5 }}>Photo: good</Sticker>
            <Spin text="SELFIE • QUIZ • ROUTINE • SELFIE • QUIZ • ROUTINE • " style={{ left: "6%", bottom: "0%" }} className="fl b">5'</Spin>
            <Note style={{ right: "34%", top: "-7%", zIndex: 5 }}>checks light and blur first</Note>
          </div>
        </div>
      </Band>

      <Marquee items={["no brand deals", "allergy filter", "pregnancy-safe mode", "ingredient clash check", "plain-language reasons", "free while we study"]} />

      <Band c="pink">
        <div className="duo">
          <div className="rel">
            <Pic name="shelf-chaos" ratio="r-wide" r={-3} float="a" alt="A crowded shelf of skincare products with question marks above it" />
            <Sticker c="white" r={8} float="b" style={{ position: "absolute", right: -10, top: -18 }}>which two are fighting?</Sticker>
          </div>
          <div>
            <h2 className="h2">Six bottles on the shelf. Nobody told you how they get along.</h2>
            <p className="lead mt-s">Most of us pick skincare from an advert, a reel or a friend's bathroom. Then we layer products that cancel each other out, or wake up red because of one ingredient we did not know we react to.</p>
            <div className="stack mt-m">
              {[["Adverts choose for you", "A brand's quiz will always end at that brand's checkout."], ["Strong actives can clash", "Retinol with an exfoliating acid on the same night is a classic way to burn your face."], ["Allergies get missed", "Fragrance hides inside toners, mists and even \"natural\" oils."]].map(([t, d]) => (
                <div key={t} className="box flat tight row" style={{ alignItems: "flex-start", flexWrap: "nowrap" }}>
                  <span className="ico round c-coral"><LuTriangleAlert /></span>
                  <div><h3 className="h4">{t}</h3><p className="small" style={{ margin: "4px 0 0" }}>{d}</p></div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </Band>

      <Band>
        <Head title="Three steps. About five minutes." lead="You do the first two. The engine does the third while you put your phone down." />
        <div className="trio">
          {[["phone-quiz", "Answer ten questions", "How your skin feels by midday, breakouts, dry patches, dark spots, allergies, climate, sun and budget.", "2 minutes", "yellow"],
            ["phone-selfie", "Take one selfie", "The app checks the light, the sharpness and how close your face is before it reads anything.", "30 seconds", "pink"],
            ["phone-routine", "Read your routine", "Morning and night steps in the right order, each with a reason and the safety notes that apply to you.", "Instant", "mint"]].map(([p, t, d, time, c], i) => (
            <article key={t} className="pcard hov">
              <Pic name={p} ratio="r-tall" alt={t} />
              <div className="pcard-b">
                <div className="row"><span className="num">{i + 1}</span><span className={`chip c-${c}`}><LuClock /> {time}</span></div>
                <h3 className="h3">{t}</h3>
                <p>{d}</p>
              </div>
            </article>
          ))}
        </div>
        <p className="mt-m"><Link to="/how-it-works" className="link">See all eight steps behind the scenes <LuArrowRight /></Link></p>
      </Band>

      <Band c="yellow">
        <Head title="Your routine reads like the back of a bottle. An honest one." lead="Directions, warnings and what was left out, printed in plain words. Flip between morning and night." />
        <RoutineLabel />
      </Band>

      <Band c="lilac">
        <Head title="Four skin types. Pick one to meet it." />
        <SkinTypeExplorer />
      </Band>

      <Band tiles>
        <Head title="What the engine checks before it answers" lead="Every routine passes through the same safety rules. If a rule removes something, the routine tells you what and why." />
        <div className="bento">
          <div className="cell withpic s4 c-mint">
            <div className="stack"><span className="ico"><LuShieldCheck /></span><h3 className="h3">Allergy filter</h3><p>Choose from eight allergy groups once. Anything tagged with them never reaches your routine.</p></div>
            <Pic name="feat-allergy" ratio="r-wide" alt="A shield blocking a fragranced mist" />
          </div>
          <div className="cell s2 c-pink"><span className="ico"><LuBaby /></span><h3 className="h3">Pregnancy-safe mode</h3><p>Retinol comes out, and a note reminds you to confirm every product with your doctor.</p></div>
          <div className="cell s2 c-yellow"><span className="ico c-white"><LuWallet /></span><h3 className="h3">Budget levels</h3><p>Low, medium or high. A tighter budget means fewer treatment steps, never a worse routine.</p></div>
          <div className="cell withpic s4 c-white">
            <Pic name="feat-conflict" ratio="r-wide" alt="Two serum bottles with a lightning bolt between them" />
            <div className="stack"><span className="ico c-pink"><LuFlaskConical /></span><h3 className="h3">Clash check</h3><p>Ingredients that should not share a routine are moved to different times of day, or one of them is dropped.</p></div>
          </div>
          <div className="cell withpic s3 c-sky">
            <div className="stack"><span className="ico c-white"><LuCamera /></span><h3 className="h3">Photo quality gate</h3><p>Too dark, too blurry or too far away? You get a tip, not a wrong answer.</p></div>
            <Pic name="feat-photo" ratio="r-sq" alt="A camera with a green tick" />
          </div>
          <div className="cell withpic s3 c-peach">
            <div className="stack"><span className="ico c-white"><LuHistory /></span><h3 className="h3">History</h3><p>Every analysis and routine is saved with its date, so you can see how your skin moves through the seasons.</p></div>
            <Pic name="feat-history" ratio="r-sq" alt="A calendar and a progress chart" />
          </div>
        </div>
        <div className="row mt-m"><Go to="/features" c="ink">Tour every feature</Go></div>
      </Band>

      <Band c="mint">
        <Head title={`${stats ? stats.ingredients : 24} ingredients on our shelf. Zero brand names.`} lead="The engine picks from six families. Slide along the shelf to meet them." />
        <FamilyShelf />
        <p className="mt-m"><Link to="/ingredients" className="link">Open the full ingredient library <LuArrowRight /></Link></p>
      </Band>

      <Band c="cobalt" tiles>
        <div className="duo top">
          <div>
            <h2 className="h2">The same question, three places to ask it.</h2>
            <p className="lead mt-s">A brand's quiz knows its own catalogue. A blog post has never seen your face. We built the one in the middle.</p>
            <Pic name="phone-bars" ratio="r-sq" r={-4} float="a" className="mt-l" alt="The app showing skin concern bars" />
          </div>
          <CompareTable />
        </div>
      </Band>

      <Band c="peach">
        <Head title="Short reads from the skin guide" lead="Written for people who do not want a chemistry degree to wash their face." />
        <ArticleCards items={ARTICLES.slice(0, 3)} />
        <div className="row mt-m"><Go to="/skin-guide" c="ink">Read all six guides</Go></div>
      </Band>

      <Band c="sky">
        <div className="duo flip">
          <div>
            <h2 className="h2">Made in a computer lab, not a marketing department.</h2>
            <p className="lead mt-s">SkinAI is the final year project of three BS Software Engineering students at The University of Faisalabad. Nobody is selling you a serum here. We are being graded.</p>
            <div className="row mt-m">{TEAM.map((m, i) => <Sticker key={m.name} c={m.c} r={[-3, 2, -2][i]}>{m.name}</Sticker>)}</div>
            <div className="row mt-m"><Go to="/about" c="yellow">Meet the team</Go></div>
          </div>
          <Pic name="about-campus" ratio="r-pano" r={2} float="a" alt="Illustration of a university building" />
        </div>
      </Band>

      <Band>
        <div className="duo top">
          <div>
            <h2 className="h2">Questions people ask first</h2>
            <Pic name="faq-hero" ratio="r-wide" r={-3} float="b" className="mt-l" alt="Speech bubbles with question marks" />
          </div>
          <div>
            <Accordion items={[FAQS[1], FAQS[2], FAQS[7], FAQS[10], FAQS[6]].map(([, q, a]) => [q, a])} />
            <p className="mt-m"><Link to="/faq" className="link">All questions and answers <LuArrowRight /></Link></p>
          </div>
        </div>
      </Band>

      <BigCTA />
    </>
  );
}
