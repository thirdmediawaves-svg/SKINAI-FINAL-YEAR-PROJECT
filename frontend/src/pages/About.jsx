// About: story, team, timeline, objectives.
import { LuTarget, LuEye, LuHeartHandshake, LuGraduationCap } from "react-icons/lu";
import { Band, BigCTA, Go, Head, Marquee, Note, Pic, Sticker } from "../components/kit.jsx";
import { Link } from "../router.jsx";
import { TEAM } from "../content/data.js";

const initials = (n) => n.split(" ").map((p) => p[0]).join("");
const STORY = [
  ["about-problem", "It started with a bathroom shelf.", "You know the one: half-used products, all with good reviews, and skin that is somehow worse. Nobody mentions on the box that three of them should never be used together."],
  ["about-idea", "The idea: ask the skin, not the advert.", "What if a system looked at your face, asked about your allergies and your budget, and then explained its advice like a patient friend who has read every label? That became our project proposal."],
  ["about-proto", "Then we had to actually build it.", "A React front end, a FastAPI back end, a PostgreSQL database, an image pipeline in OpenCV and a rule engine with safety checks. The model that reads the photo is the phase we are working on next."],
];
const STAGES = [
  ["about-proposal", "Proposal", "Done", "Problem, objectives, scope and the tools we would use."],
  ["about-srs", "Requirements (SRS)", "Done", "11 use cases, 21 functional and 11 non-functional requirements, with UML diagrams."],
  ["about-proto", "Working system", "Done", "Sign up, role-based login, questionnaire, photo check, routine engine, dashboards and this website."],
  ["about-model", "AI model", "In progress", "Training and testing the CNN skin classifier with transfer learning."],
];
const GOALS = [
  "Classify skin type and common concerns from a selfie with a CNN.", "Collect lifestyle, allergy and budget details through a short questionnaire.", "Recommend ingredients, not brands, with a rule-based engine.",
  "Filter out allergens and unsafe ingredient combinations.", "Explain every recommendation in plain language.", "Store profiles, history and the knowledge base in a relational database.",
];

export default function About() {
  return (
    <>
      <Band first c="sky" tiles>
        <div className="hero-grid">
          <div>
            <Sticker c="yellow" r={-3}>BS Software Engineering, batch 2023</Sticker>
            <h1 className="h1 mt-s">Three students and one stubborn question.</h1>
            <p className="lead">Why is it so hard to find skincare advice that is about your skin and not about somebody's sales target? SkinAI is our final year project, and our answer.</p>
            <div className="row"><Go to="/how-it-works" lg>See what we built</Go><Link to="/contact" className="btn btn-lg">Say hello</Link></div>
          </div>
          <div className="collage">
            <Pic name="about-hero" float="a" r={-3} className="co-a" alt="A desk with a laptop, books and sticky notes" />
            <Pic name="about-team" float="b" r={5} className="co-b" alt="Three students around a laptop" />
            <Pic name="about-idea" shape="round" float="c" className="co-c" alt="A light bulb" />
            <Sticker c="pink" r={-8} float="c" big style={{ left: "0%", bottom: "12%", zIndex: 5 }}>graded, not sponsored</Sticker>
            <Note style={{ right: "6%", top: "38%", zIndex: 5 }} flip>that is us</Note>
          </div>
        </div>
      </Band>

      <Marquee items={["The University of Faisalabad", "Department of Computer Science", "Final Year Project", "BS Software Engineering"]} />

      <Band>
        <Head title="How we got here" />
        <div className="zig">
          {STORY.map(([pic, t, d], i) => (
            <div key={t} className="zig-row">
              <Pic name={pic} ratio="r-sq" r={i % 2 ? 3 : -3} float={["a", "b", "c"][i]} alt={t} />
              <div><h3 className="h2" style={{ fontSize: "clamp(30px,3.6vw,52px)" }}>{t}</h3><p className="lead mt-s">{d}</p></div>
            </div>
          ))}
        </div>
      </Band>

      <Band c="yellow">
        <Head title="What we are trying to do" />
        <div className="trio">
          {[[LuTarget, "Mission", "Give anyone a safe, personal skincare routine they can understand, for free.", "white"], [LuEye, "Vision", "Skincare choices based on skin and evidence. Marketing can wait outside.", "pink"], [LuHeartHandshake, "Values", "Honesty about limits, safety before results, privacy by default, and plain words.", "mint"]].map(([Icon, t, d, c], i) => (
            <div key={t} className={`box hov c-${c}`} style={{ transform: `rotate(${[-1.2, 1, -0.6][i]}deg)` }}><span className="ico c-white"><Icon /></span><h3 className="h3 mt-s">{t}</h3><p>{d}</p></div>
          ))}
        </div>
      </Band>

      <Band c="pink">
        <Head title="The team" lead="Three developers and the supervisor who kept asking the hard questions." />
        <div className="quad">
          {TEAM.map((m, i) => (
            <div key={m.name} className="box hov center">
              <div className={`pic round fl ${["a", "b", "c"][i]} c-${m.c}`} style={{ width: 120, margin: "0 auto 16px", display: "grid", placeItems: "center", font: "700 40px var(--display)", lineHeight: 1 }}>{initials(m.name)}</div>
              <h3 className="h3">{m.name}</h3><p className="small grey" style={{ margin: "4px 0 10px" }}>{m.id}</p><p className="small">{m.role}</p>
            </div>
          ))}
          <div className="box hov center c-yellow">
            <div className="pic round fl b c-white" style={{ width: 120, margin: "0 auto 16px", display: "grid", placeItems: "center", fontSize: 46, lineHeight: 1 }}><LuGraduationCap /></div>
            <h3 className="h3">Rana Hassam Ahmed</h3><p className="small" style={{ margin: "4px 0 10px" }}>Project supervisor</p><p className="small">Guidance, reviews and evaluation</p>
          </div>
        </div>
      </Band>

      <Band c="mint">
        <Head title="Where the project stands" lead="Four stages. Three are finished." />
        <div className="quad">
          {STAGES.map(([pic, t, st, d], i) => (
            <article key={t} className="pcard hov">
              <Pic name={pic} ratio="r-sq" alt={t} />
              <div className="pcard-b"><div className="row"><span className="num">{i + 1}</span><span className={`chip c-${st === "Done" ? "mint" : "yellow"}`}>{st}</span></div><h3 className="h3">{t}</h3><p className="small">{d}</p></div>
            </article>
          ))}
        </div>
      </Band>

      <Band c="lilac">
        <div className="duo top">
          <div><h2 className="h2">The six objectives from our proposal</h2><p className="lead mt-s">These are what the project is marked against.</p><Pic name="about-srs" ratio="r-sq" r={-3} float="a" className="mt-l" alt="A whiteboard with a system diagram" /></div>
          <div className="tl">{GOALS.map((g, i) => <div key={g} className="tl-i box flat tight"><span className="num">{i + 1}</span><p style={{ margin: 0, fontWeight: 700 }}>{g}</p></div>)}</div>
        </div>
      </Band>

      <Band c="cobalt" tiles>
        <Head title="What it is built with" lead="The same tools listed in our proposal." />
        <div className="row" style={{ gap: 14 }}>
          {["Python 3.11", "FastAPI", "React", "PostgreSQL", "OpenCV", "TensorFlow / Keras", "MobileNetV2", "JWT + bcrypt", "GitHub", "Render", "Neon", "VS Code", "Google Colab", "Postman", "Figma"].map((t, i) => (
            <Sticker key={t} big c={["yellow", "white", "pink", "mint", "sky", "lilac"][i % 6]} r={[-3, 2, -1, 3, -2, 1][i % 6]} float={["a", "b", "c"][i % 3]}>{t}</Sticker>
          ))}
        </div>
      </Band>

      <Band c="peach">
        <div className="duo flip">
          <div>
            <h2 className="h2">The University of Faisalabad</h2>
            <p className="lead mt-s">Department of Computer Science. Our thanks to our supervisor, to the faculty who reviewed the proposal and the SRS, and to everyone who tested early versions.</p>
            <div className="row mt-m"><Go to="/contact" c="ink">Contact the team</Go></div>
          </div>
          <Pic name="about-campus" ratio="r-pano" r={2} float="b" alt="A university building with trees" />
        </div>
      </Band>

      <BigCTA title="We built it. Come and try to break it." />
    </>
  );
}
