// Pricing: plans, full comparison, shelf calculator.
import { useState } from "react";
import { Accordion, Band, BigCTA, Go, Head, Marquee, No, Pic, Sticker, Yes } from "../components/kit.jsx";
import { Link } from "../router.jsx";

const PLANS = [
  { name: "Free", m: 0, c: "", for: "Everything that exists today.", cta: ["Create my account", "/register", "blue"], live: true,
    list: ["Skin type and concern analysis", "Morning and night routine with reasons", "Allergy, pregnancy and clash checks", "History of every result", "Delete photos or the account any time"] },
  { name: "Premium", m: 299, c: "pop2", for: "For people who want to track progress.", cta: ["Tell me when it opens", "/contact", "ink"],
    list: ["Everything in Free", "Progress photos side by side", "A reminder to re-check every month", "Seasonal routine switch", "Priority replies"] },
  { name: "Clinic", m: 2499, c: "", for: "For skin clinics and salons.", cta: ["Talk to the team", "/contact", "yellow"],
    list: ["Several client profiles", "Printable routine sheets", "Your clinic's name on the sheet", "Monthly usage report", "Email support"] },
];
const ROWS = [["Skin type and concern analysis", 1, 1, 1], ["Photo quality check", 1, 1, 1], ["Morning and night routine", 1, 1, 1], ["Reason on every step", 1, 1, 1], ["Allergy and pregnancy rules", 1, 1, 1],
  ["Ingredient clash check", 1, 1, 1], ["History of results", 1, 1, 1], ["Delete data any time", 1, 1, 1], ["Progress photo comparison", 0, 1, 1], ["Monthly re-check reminder", 0, 1, 1],
  ["Seasonal routine switch", 0, 1, 1], ["Multiple client profiles", 0, 0, 1], ["Printable routine sheets", 0, 0, 1], ["Usage reports", 0, 0, 1]];

function Calculator() {
  const [n, setN] = useState(8);
  const [price, setPrice] = useState(1500);
  const [bad, setBad] = useState(40);
  const total = n * price, waste = Math.round(total * bad / 100);
  return (
    <div className="box stack">
      <label htmlFor="calc-n">Products you buy in a year: <b>{n}</b><input id="calc-n" type="range" min="1" max="30" value={n} onChange={(e) => setN(+e.target.value)} /></label>
      <label htmlFor="calc-p">Average price of one: <b>PKR {price.toLocaleString()}</b><input id="calc-p" type="range" min="300" max="8000" step="100" value={price} onChange={(e) => setPrice(+e.target.value)} /></label>
      <label htmlFor="calc-b">How many did not suit you: <b>{bad}%</b><input id="calc-b" type="range" min="0" max="100" step="5" value={bad} onChange={(e) => setBad(+e.target.value)} /></label>
      <div className="pair">
        <div className="box flat tight c-tile"><div className="small">Spent in a year</div><div className="h2" style={{ fontSize: 34 }}>PKR {total.toLocaleString()}</div></div>
        <div className="box flat tight c-coral"><div className="small">Left on the shelf, unused</div><div className="h2" style={{ fontSize: 34 }}>PKR {waste.toLocaleString()}</div></div>
      </div>
      <p className="small grey" style={{ margin: 0 }}>Your own numbers, simple multiplication. Knowing your skin type and your clashes before buying is how that second number shrinks.</p>
    </div>
  );
}

export default function Pricing() {
  const [yearly, setYearly] = useState(false);
  const price = (m) => (m === 0 ? "PKR 0" : `PKR ${(yearly ? m * 10 : m).toLocaleString()}`);
  return (
    <>
      <Band first c="yellow" tiles>
        <div className="hero-grid">
          <div>
            <Sticker c="white" r={-3}>No card. No trial. No catch.</Sticker>
            <h1 className="h1 mt-s">Free today. Honest about tomorrow.</h1>
            <p className="lead">Every feature that exists is free while SkinAI is a university project. The paid plans on this page are planned, clearly marked, and take no payment.</p>
            <div className="row"><Go to="/register" lg>Start free</Go><a href="#plans" className="btn btn-lg" onClick={(e) => { e.preventDefault(); document.getElementById("plans")?.scrollIntoView({ behavior: "smooth" }); }}>Compare plans</a></div>
          </div>
          <div className="collage">
            <Pic name="price-hero" float="a" r={-3} className="co-a" alt="Price tags above skincare bottles" />
            <Pic name="price-free" float="b" r={6} className="co-b" alt="A gift box" />
            <Pic name="feat-budget" shape="round" float="c" className="co-c" alt="Coins and bottles" />
            <Sticker c="pink" r={-8} float="b" big style={{ left: "4%", bottom: "8%", zIndex: 5 }}>PKR 0</Sticker>
          </div>
        </div>
      </Band>

      <Marquee c="ink" items={["free while we study", "no card needed", "no adverts", "no brand commissions", "your data stays yours"]} />

      <Band id="plans">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 44 }}>
          <h2 className="h2">Three plans, one of them real.</h2>
          <span className="tog"><span>Monthly</span><button className={yearly ? "on" : ""} onClick={() => setYearly(!yearly)} aria-label="Switch to yearly prices"><i /></button><span>Yearly <span className="chip c-pink">2 months free</span></span></span>
        </div>
        <div className="plans">
          {PLANS.map((p) => (
            <div key={p.name} className={`plan ${p.c}`}>
              {p.live ? <Sticker c="mint" r={4}>Available now</Sticker> : <Sticker c="white" r={4}>Planned</Sticker>}
              <h3 className="h3">{p.name}</h3>
              <p style={{ margin: 0 }}>{p.for}</p>
              <div className="price">{price(p.m)}{p.m > 0 && <small> /{yearly ? "year" : "month"}</small>}</div>
              <ul className="ticks">{p.list.map((x) => <li key={x}>{x}</li>)}</ul>
              <Link to={p.cta[1]} className={`btn btn-${p.cta[2]} btn-block`}>{p.cta[0]}</Link>
            </div>
          ))}
        </div>
        <p className="small grey mt-m">Prices in Pakistani Rupees, shown for demonstration. Premium and Clinic are not on sale and this website takes no payments.</p>
      </Band>

      <Band c="mint">
        <Head title="What PKR 0 gets you" lead="Not a teaser version. The whole thing." />
        <div className="trio">
          {[["phone-bars", "A skin profile", "Skin type plus three concern scores, with confidence shown on each."], ["phone-routine", "A routine with reasons", "Morning and night steps, in order, each one explained."], ["feat-history", "A diary of your skin", "Every result saved with its date, and deleted the moment you ask."]].map(([p, t, d]) => (
            <article key={t} className="pcard hov"><Pic name={p} ratio="r-land" alt={t} /><div className="pcard-b"><h3 className="h3">{t}</h3><p>{d}</p></div></article>
          ))}
        </div>
      </Band>

      <Band c="white">
        <Head title="Every feature, plan by plan" />
        <div className="tbl-w">
          <table className="tbl">
            <thead><tr><th></th><th className="us">Free</th><th>Premium</th><th>Clinic</th></tr></thead>
            <tbody>{ROWS.map(([f, ...v]) => <tr key={f}><td>{f}</td>{v.map((x, i) => <td key={i} className={i === 0 ? "us" : ""}>{x ? <Yes /> : <No />}</td>)}</tr>)}</tbody>
          </table>
        </div>
      </Band>

      <Band c="pink">
        <div className="duo top">
          <div>
            <h2 className="h2">The real cost is the shelf of things that did not work.</h2>
            <p className="lead mt-s">Move the sliders to match your own year of skincare shopping.</p>
            <div className="mt-m"><Calculator /></div>
          </div>
          <div className="stack">
            <Pic name="price-calc" ratio="r-wide" r={3} float="a" alt="A receipt and a stack of coins" />
            <Pic name="price-waste" ratio="r-wide" r={-3} float="b" alt="Unused products heading for the bin" style={{}} />
          </div>
        </div>
      </Band>

      <Band c="sky">
        <div className="duo flip">
          <div>
            <h2 className="h2">Why is it free?</h2>
            <p className="lead mt-s">Because it is a final year project. Our reward is a grade, a working system and what we learned building it.</p>
            <ul className="ticks mt-m"><li>No brand pays to be recommended</li><li>No adverts anywhere on the site</li><li>Your data is never sold or shared</li><li>If paid plans open, the free plan stays</li></ul>
          </div>
          <Pic name="about-campus" ratio="r-pano" r={-2} float="c" alt="A university building" />
        </div>
      </Band>

      <Band c="lilac">
        <div className="pair">
          <article className="pcard"><Pic name="price-premium" ratio="r-land" alt="A calendar and the history screen" /><div className="pcard-b"><div className="row"><h3 className="h3">Premium, when it opens</h3><span className="chip">Planned</span></div><p>For people who want to see change over months: progress photos, reminders and a routine that follows the seasons.</p><Link to="/contact" className="btn btn-ink" style={{ alignSelf: "flex-start" }}>Join the waiting list</Link></div></article>
          <article className="pcard"><Pic name="price-clinic" ratio="r-land" alt="A small clinic building" /><div className="pcard-b"><div className="row"><h3 className="h3">Clinic, for professionals</h3><span className="chip">Planned</span></div><p>For clinics and salons that want a consistent, printable routine sheet for each client, with their own name on it.</p><Link to="/contact" className="btn btn-yellow" style={{ alignSelf: "flex-start" }}>Talk to the team</Link></div></article>
        </div>
      </Band>

      <Band>
        <div className="duo top">
          <div><h2 className="h2">Money questions</h2><Pic name="faq-account" ratio="r-sq" r={-3} float="a" className="mt-l" alt="An account card and a key" /></div>
          <Accordion items={[
            ["Is the free plan really free?", "Yes. Every feature that exists today is free. You do not enter a card."],
            ["Will free features be moved to a paid plan later?", "No. If paid plans open, what is free now stays free."],
            ["Can I pay for Premium today?", "No. Premium and Clinic are plans for the future and nothing on this website takes payment."],
            ["Do you earn money when I buy a product?", "No. SkinAI recommends ingredient types, not brands, and has no shop links."],
            ["What happens to my data if I upgrade one day?", "It stays with your account: history, answers and routines."],
            ["Why are the prices in rupees?", "The project was built in Pakistan, for people shopping in Pakistan."],
          ]} />
        </div>
      </Band>

      <BigCTA title="The best price for good advice is zero." />
    </>
  );
}
