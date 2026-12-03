// Skin guide (journal), article pages and the 404 page.
import { useState } from "react";
import { LuArrowRight, LuArrowLeft, LuClock, LuLightbulb, LuRotateCw } from "react-icons/lu";
import { Band, BigCTA, Go, Head, Marquee, Note, Pic, Spin, Sticker, Tabs } from "../components/kit.jsx";
import { Link } from "../router.jsx";
import { ARTICLES } from "../content/articles.js";
import { SKIN_TYPES } from "../content/data.js";
import { GLOSSARY, MYTHS, SEASONS } from "../content/extra.js";
import { ArticleCards } from "./Home.jsx";

function Myth({ myth, fact, c }) {
  const [on, setOn] = useState(false);
  return (
    <button className={`myth c-${on ? "white" : c}`} onClick={() => setOn(!on)} aria-pressed={on}>
      <span className="chip">{on ? "Fact" : "Myth"}</span>
      <p key={String(on)} className="h3 pop" style={{ fontSize: 22 }}>{on ? fact : `“${myth}”`}</p>
      <span className="small" style={{ display: "inline-flex", gap: 6, alignItems: "center", fontWeight: 700 }}><LuRotateCw /> {on ? "Show the myth" : "Tap for the truth"}</span>
    </button>
  );
}

export function SkinGuide() {
  const tags = ["All", ...new Set(ARTICLES.map((a) => a.tag))];
  const [tag, setTag] = useState("All");
  const shown = tag === "All" ? ARTICLES : ARTICLES.filter((a) => a.tag === tag);
  const lead = ARTICLES[1];
  return (
    <>
      <Band first c="pink" tiles>
        <div className="hero-grid">
          <div>
            <Sticker c="yellow" r={-3}>6 guides, about 20 minutes in total</Sticker>
            <h1 className="h1 mt-s">Skincare without the chemistry lecture.</h1>
            <p className="lead">Short guides in plain language: what your skin type is, what order to put things on, what never to mix, and why sunscreen keeps coming up.</p>
            <div className="row"><a href="#guides" className="btn btn-blue btn-lg" onClick={(e) => { e.preventDefault(); document.getElementById("guides")?.scrollIntoView({ behavior: "smooth" }); }}>Start reading</a><Go to="/ingredients" c="yellow" lg>Browse ingredients</Go></div>
          </div>
          <div className="collage">
            <Pic name="guide-hero" shape="arch" float="a" className="co-a" alt="A person with a towel headband and dots of cream on their face" />
            <Pic name="art-sunscreen" float="b" r={6} className="co-b" alt="A person in a sun hat with sunscreen" />
            <Pic name="hero-shelf" shape="round" float="c" className="co-c" alt="Bottles on a shelf" />
            <Spin text="READ • LEARN • GLOW • READ • LEARN • GLOW • " c="#b8ebd2" style={{ left: "2%", bottom: "2%" }} className="fl b">Aa</Spin>
            <Note style={{ right: "2%", top: "42%", zIndex: 5 }} flip>SPF, always</Note>
          </div>
        </div>
      </Band>

      <Marquee c="cobalt" items={["skin types", "routine order", "what not to mix", "sunscreen", "patch testing", "acne-prone skin"]} />

      <Band>
        <Link to={`/skin-guide/${lead.slug}`} className="duo" style={{ textDecoration: "none" }}>
          <Pic name={lead.cover} ratio="r-land" r={-2} float="a" alt="" />
          <div>
            <div className="row"><Sticker c="coral" r={-3}>Start here</Sticker><span className="small grey"><LuClock /> {lead.minutes} min read</span></div>
            <h2 className="h2 mt-s">{lead.title}</h2>
            <p className="lead mt-s">{lead.summary}</p>
            <p className="mt-m"><span className="link">Read the guide <LuArrowRight /></span></p>
          </div>
        </Link>
      </Band>

      <Band c="yellow" id="guides">
        <Head title="All the guides" />
        <Tabs items={tags.map((t) => [t, t])} value={tag} onChange={setTag} />
        <ArticleCards items={shown} />
      </Band>

      <Band c="lilac">
        <Head title="Skin type cheat sheet" lead="Four types, one line each. The first guide shows you how to test yours at home." />
        <div className="quad">
          {SKIN_TYPES.map((s, i) => (
            <article key={s.id} className="pcard hov">
              <Pic name={s.pic} ratio="r-tall" alt={`${s.name} skin`} />
              <div className="pcard-b"><h3 className="h3">{s.name}</h3><p>{s.line}</p><ul className="ticks small">{s.plan.slice(0, 2).map((x) => <li key={x}>{x}</li>)}</ul></div>
            </article>
          ))}
        </div>
      </Band>

      <Band tiles>
        <Head title="Eight things people believe about skin" lead="Tap a card to turn the myth over." />
        <div className="quad">{MYTHS.map(([m, f, c]) => <Myth key={m} myth={m} fact={f} c={c} />)}</div>
      </Band>

      <Band c="sky">
        <Head title="A routine for every season in Punjab" lead="Your skin in June is not your skin in January. Small changes are enough." />
        <div className="trio">
          {SEASONS.map((s) => (
            <article key={s.name} className="pcard hov">
              <Pic name={s.pic} ratio="r-sq" alt={`${s.name} illustration`} />
              <div className="pcard-b"><div className="row"><h3 className="h3">{s.name}</h3><span className={`chip c-${s.c}`}>{s.line}</span></div><ul className="ticks">{s.tips.map((t) => <li key={t}>{t}</li>)}</ul></div>
            </article>
          ))}
        </div>
      </Band>

      <Band c="mint">
        <div className="duo top">
          <div>
            <h2 className="h2">Twelve words worth knowing</h2>
            <p className="lead mt-s">The vocabulary on the back of every bottle, translated.</p>
            <Pic name="ing-label" ratio="r-tall" r={-3} float="b" className="mt-l" alt="A product label under a magnifying glass" />
          </div>
          <div className="pair">
            {GLOSSARY.map(([t, d]) => <div key={t} className="box flat tight"><h3 className="h4">{t}</h3><p className="small" style={{ margin: "6px 0 0" }}>{d}</p></div>)}
          </div>
        </div>
      </Band>

      <Band c="peach">
        <div className="duo">
          <div>
            <h2 className="h2">Reading is good. A routine written for you is better.</h2>
            <p className="lead mt-s">Everything in these guides is already built into the engine. It applies the rules to your skin so you do not have to memorise them.</p>
            <div className="row mt-m"><Go to="/register">Get my routine</Go><Link to="/how-it-works" className="btn">How it works</Link></div>
          </div>
          <Pic name="how-routine" ratio="r-wide" r={3} float="a" alt="Four numbered skincare products" />
        </div>
      </Band>

      <BigCTA />
    </>
  );
}

export function Article({ slug }) {
  const a = ARTICLES.find((x) => x.slug === slug);
  if (!a) return <NotFound />;
  const others = ARTICLES.filter((x) => x.slug !== slug).slice(0, 3);
  return (
    <>
      <Band first c={a.c} tiles>
        <div className="hero-grid">
          <div>
            <div className="crumbs"><Link to="/skin-guide"><LuArrowLeft /> All guides</Link></div>
            <div className="row"><Sticker c="white" r={-3}>{a.tag}</Sticker><span className="small"><LuClock /> {a.minutes} min read</span></div>
            <h1 className="h1 mt-s" style={{ fontSize: "clamp(40px,5.4vw,80px)" }}>{a.title}</h1>
            <p className="lead">{a.summary}</p>
          </div>
          <Pic name={a.cover} ratio="r-land" r={3} float="a" alt="" />
        </div>
      </Band>
      <Band c="white" wrap="thin">
        <article className="prose">
          {a.body.map(([type, content], i) => {
            if (type === "h") return <h2 key={i}>{content}</h2>;
            if (type === "ul") return <ul key={i}>{content.map((x) => <li key={x}>{x}</li>)}</ul>;
            if (type === "ol") return <ol key={i}>{content.map((x) => <li key={x}>{x}</li>)}</ol>;
            if (type === "tip") return <div key={i} className="tipb"><LuLightbulb /><p>{content}</p></div>;
            return <p key={i}>{content}</p>;
          })}
          <p className="small grey mt-m">This guide is general cosmetic information, not medical advice.</p>
        </article>
      </Band>
      <Band c="yellow">
        <Head title="Keep reading" />
        <ArticleCards items={others} />
      </Band>
      <BigCTA />
    </>
  );
}

export function NotFound() {
  return (
    <Band first c="yellow" tiles>
      <div className="hero-grid">
        <div>
          <Sticker c="coral" r={-4}>Error 404</Sticker>
          <h1 className="h1 mt-s">This page washed off.</h1>
          <p className="lead">The address is wrong or the page has moved. The rest of the site is still here.</p>
          <div className="row"><Go to="/" lg>Back to the home page</Go><Link to="/contact" className="btn btn-lg">Tell us what broke</Link></div>
        </div>
        <Pic name="notfound" ratio="r-sq" shape="blob" float="a" alt="A puzzled face with a question mark" />
      </div>
    </Band>
  );
}
