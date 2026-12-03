// Ingredient library: families, live searchable library, clash checker, label reading guide.
import { useEffect, useMemo, useState } from "react";
import { LuSearch, LuSun, LuMoon, LuX, LuChevronDown, LuClock, LuUser, LuTriangleAlert, LuCircleCheck, LuCircleX } from "react-icons/lu";
import { api } from "../api.js";
import { Band, BigCTA, Go, Head, Marquee, Note, Pic, Sticker } from "../components/kit.jsx";
import { FAMILIES } from "../content/data.js";

const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const CONCERN = { acne: "Breakouts", dryness: "Dryness", pigmentation: "Dark spots", oiliness: "Oiliness", sensitivity: "Sensitivity", general: "General care" };

function Library({ data }) {
  const [q, setQ] = useState("");
  const [cat, setCat] = useState("all");
  const [skin, setSkin] = useState("all");
  const [concern, setConcern] = useState("all");
  const [gentle, setGentle] = useState(false);
  const [open, setOpen] = useState(null);
  const list = useMemo(() => {
    const term = q.trim().toLowerCase();
    return data.ingredients.filter((i) => (cat === "all" || i.category === cat) && (skin === "all" || i.skin_types.includes(skin)) && (concern === "all" || i.concerns.includes(concern))
      && (!gentle || i.strength === "gentle") && (!term || i.name.toLowerCase().includes(term) || i.function.toLowerCase().includes(term)));
  }, [data, q, cat, skin, concern, gentle]);
  const reset = () => { setQ(""); setCat("all"); setSkin("all"); setConcern("all"); setGentle(false); };
  return (
    <>
      <div className="toolbar">
        <div className="search"><LuSearch /><input id="ing-search" placeholder="Search, for example niacinamide" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search ingredients" />{q && <button className="x" onClick={() => setQ("")} aria-label="Clear search"><LuX /></button>}</div>
        <select id="ing-cat" value={cat} onChange={(e) => setCat(e.target.value)} aria-label="Category"><option value="all">All steps</option>{["cleanser", "treatment", "moisturizer", "sunscreen"].map((c) => <option key={c} value={c}>{cap(c)}</option>)}</select>
        <select id="ing-skin" value={skin} onChange={(e) => setSkin(e.target.value)} aria-label="Skin type"><option value="all">Any skin type</option>{["oily", "dry", "normal", "combination"].map((c) => <option key={c} value={c}>{cap(c)}</option>)}</select>
        <select id="ing-concern" value={concern} onChange={(e) => setConcern(e.target.value)} aria-label="Concern"><option value="all">Any concern</option>{Object.entries(CONCERN).slice(0, 5).map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select>
        <label className="checkl"><input id="ing-gentle" type="checkbox" checked={gentle} onChange={(e) => setGentle(e.target.checked)} /> Gentle only</label>
      </div>
      <p className="small"><b>{list.length}</b> of {data.ingredients.length} ingredients {list.length !== data.ingredients.length && <button className="link" style={{ fontSize: 14.5, marginLeft: 8 }} onClick={reset}>Clear filters</button>}</p>
      <div className="ing">
        {list.map((i) => (
          <article key={i.id} className={`ing-c ${open === i.id ? "open" : ""}`}>
            <div className="ing-top"><span className={`chip cat-${i.category}`}>{cap(i.category)}</span><span className={`chip ${i.strength === "active" ? "c-coral" : "c-none"}`}>{i.strength === "active" ? "Strong active" : "Gentle"}</span></div>
            <h3 className="h4">{i.name}</h3>
            <p>{cap(i.function)}.</p>
            <div className="ing-meta"><span>{i.time_of_day.includes("AM") && <LuSun />}{i.time_of_day.includes("PM") && <LuMoon />} {i.time_of_day}</span><span>{i.skin_types.length === 4 ? "All skin types" : i.skin_types.map(cap).join(", ")}</span></div>
            <button className="link" style={{ fontSize: 15 }} onClick={() => setOpen(open === i.id ? null : i.id)}>{open === i.id ? "Hide details" : "Details"} <LuChevronDown /></button>
            {open === i.id && (
              <div className="ing-d pop">
                <p><b>Helps with:</b> {i.concerns.map((c) => CONCERN[c] || cap(c)).join(", ")}</p>
                <p><b>Allergy tags:</b> {i.allergy_tags.length ? i.allergy_tags.map((a) => data.allergy_labels[a] || a).join(", ") : "none"}</p>
                <p><b>Do not mix with:</b> {i.conflicts.length ? i.conflicts.join(", ") : "no known clashes"}</p>
              </div>
            )}
          </article>
        ))}
      </div>
      {list.length === 0 && <div className="empty">Nothing matches those filters. <button className="link" onClick={reset}>Clear filters</button></div>}
    </>
  );
}

// Pick two ingredients and see whether the engine would let them share a routine.
function ClashChecker({ data }) {
  const actives = data.ingredients.filter((i) => i.category === "treatment" || i.strength === "active");
  const [a, setA] = useState(actives.find((i) => i.name.startsWith("Retinol"))?.name || actives[0].name);
  const [b, setB] = useState(actives.find((i) => i.name.startsWith("Salicylic acid 2"))?.name || actives[1].name);
  const A = actives.find((i) => i.name === a), B = actives.find((i) => i.name === b);
  const same = a === b;
  const listed = A.conflicts.includes(b) || B.conflicts.includes(a);
  const twin = !same && A.strength === "active" && B.strength === "active" && a.split(" ")[0].toLowerCase() === b.split(" ")[0].toLowerCase();
  const split = !listed && !twin && !same && A.strength === "active" && B.strength === "active";
  const v = same ? ["yellow", LuTriangleAlert, "That is the same ingredient twice.", "Pick two different ones."]
    : listed ? ["coral", LuCircleX, "Keep these apart.", "They are on each other's conflict list. The engine never puts them in the same morning or night routine."]
    : twin ? ["coral", LuCircleX, "Too much of the same active.", "Two products built on the same strong active is over-exfoliation waiting to happen. The engine keeps one."]
    : split ? ["yellow", LuTriangleAlert, "Fine, but not at the same time.", "Both are strong actives with no listed clash. The engine would give one to the morning and one to the night, and only one in total for sensitive skin."]
    : ["mint", LuCircleCheck, "These get along.", "No clash is listed, so they can share a routine."];
  const Icon = v[1];
  return (
    <div className="box stack">
      <div className="pair">
        <label>First ingredient<select id="clash-a" value={a} onChange={(e) => setA(e.target.value)}>{actives.map((i) => <option key={i.id}>{i.name}</option>)}</select></label>
        <label>Second ingredient<select id="clash-b" value={b} onChange={(e) => setB(e.target.value)}>{actives.map((i) => <option key={i.id}>{i.name}</option>)}</select></label>
      </div>
      <div key={a + b} className={`verdict c-${v[0]} pop`}><span className="ico round c-white"><Icon /></span><div><h3 className="h3">{v[2]}</h3><p style={{ margin: "6px 0 0" }}>{v[3]}</p></div></div>
    </div>
  );
}

const TAGS = [["Fragrance / perfume", "Listed as parfum or fragrance. The most common cause of reactions to cosmetics."], ["Salicylates", "Relatives of aspirin. Salicylic acid (BHA) is the main one in skincare."],
  ["Benzoyl peroxide", "A strong acne treatment that some people react to with redness and swelling."], ["Essential oils", "Tea tree, lavender, citrus oils. Natural does not mean gentle."],
  ["Drying alcohol", "Alcohol denat. high on a label can sting and dry sensitive skin."], ["Sulfates", "Foaming agents such as SLS that can strip dry or sensitive skin."],
  ["Lanolin", "Wool wax. Excellent for cracked skin, but a known allergen for some."], ["Nut oils and butters", "Shea, almond and similar. Flag them if you have a nut allergy."]];

export default function Ingredients() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => { api("/api/public/ingredients").then(setData).catch((e) => setError(e.message)); }, []);
  const by = (t) => (data ? data.ingredients.filter((i) => i.time_of_day === t).map((i) => i.name) : []);
  return (
    <>
      <Band first c="mint" tiles>
        <div className="hero-grid">
          <div>
            <Sticker c="white" r={-3}>Straight from our database</Sticker>
            <h1 className="h1 mt-s">Know what is in the bottle before it is on your face.</h1>
            <p className="lead">This is the same knowledge base the engine chooses from. Search it, filter it, and check which ingredients should never share a night.</p>
            <div className="row"><a href="#library" className="btn btn-blue btn-lg" onClick={(e) => { e.preventDefault(); document.getElementById("library")?.scrollIntoView({ behavior: "smooth" }); }}>Open the library</a><Go to="/register" c="yellow" lg>Let the engine pick for me</Go></div>
          </div>
          <div className="collage">
            <Pic name="ing-hero" shape="arch" float="a" className="co-a" alt="A serum bottle beside a green sprig and a flask" />
            <Pic name="ing-lab" float="b" r={5} className="co-b" alt="Lab glassware" />
            <Pic name="ing-antiox" shape="round" float="c" className="co-c" alt="Citrus slices and a vitamin C serum" />
            <Sticker c="yellow" r={-8} float="b" big style={{ left: "0%", bottom: "10%", zIndex: 5 }}>0 brand names</Sticker>
            <Note style={{ right: "0%", top: "36%", zIndex: 5 }} flip>vitamin C lives here</Note>
          </div>
        </div>
      </Band>

      <Marquee c="pink" items={["niacinamide", "hyaluronic acid", "ceramides", "salicylic acid", "vitamin C", "retinol", "azelaic acid", "zinc oxide"]} />

      <Band>
        <Head title="Six families, and what each one is for" lead="Almost every product on a shelf belongs to one of these." />
        <div className="trio">
          {FAMILIES.map((f) => (
            <article key={f.name} className="pcard hov">
              <Pic name={f.pic} ratio="r-land" alt={`${f.name} illustration`} />
              <div className="pcard-b">
                <h3 className="h3">{f.name}</h3>
                <p>{f.does}</p>
                <p className="small grey">Examples: {f.ex}</p>
                <div className="row"><span className={`chip c-${f.c}`}><LuClock /> {f.when}</span></div>
                <p className="small" style={{ display: "flex", gap: 8 }}><LuUser style={{ flexShrink: 0, marginTop: 3 }} /> {f.who}</p>
              </div>
            </article>
          ))}
        </div>
      </Band>

      <Band c="sky" id="library">
        <Head title="The library" lead="Loaded live from the project database. When the admin adds an ingredient, it appears here." />
        {error && <div className="alert alert-error">{error}</div>}
        {!data && !error && <div className="empty">Loading the ingredient library...</div>}
        {data && <Library data={data} />}
      </Band>

      <Band c="pink">
        <div className="duo top">
          <div>
            <h2 className="h2">Will these two fight?</h2>
            <p className="lead mt-s">Pick any two treatments. The answer comes from the same conflict rules the engine uses when it builds a routine.</p>
            <div className="mt-m">{data ? <ClashChecker data={data} /> : <div className="empty">Loading...</div>}</div>
          </div>
          <div className="rel">
            <Pic name="ing-mix" ratio="r-wide" r={3} float="a" alt="Two products with a red cross between them" />
            <Sticker c="white" r={-6} float="b" big style={{ position: "absolute", left: -14, bottom: -16 }}>retinol + acids = no</Sticker>
          </div>
        </div>
      </Band>

      <Band c="lilac">
        <div className="duo">
          <Pic name="ing-label" ratio="r-tall" r={-3} float="a" alt="The back label of a bottle under a magnifying glass" />
          <div>
            <h2 className="h2">How to read the back of a bottle</h2>
            <p className="lead mt-s">Five things the label tells you, if you know where to look.</p>
            <div className="tl mt-m">
              {[["Order means amount", "Ingredients are listed from the largest amount to the smallest. Whatever comes first is most of the product."], ["The first five matter most", "They usually make up the bulk of the formula. An active listed near the end is there in a tiny amount."],
                ["The open-jar symbol", "A little jar marked 12M means: use within 12 months of opening."], ["Fragrance hides in plain sight", "Look for parfum, fragrance or essential oil names. “Unscented” can still contain masking fragrance."],
                ["Percentages are a clue", "Niacinamide 5%, salicylic acid 2%, retinol 0.25%. A sensible strength beats a dramatic one."]].map(([t, d], i) => (
                <div key={t} className="tl-i box flat tight"><span className="num">{i + 1}</span><h3 className="h4">{t}</h3><p className="small" style={{ margin: "4px 0 0" }}>{d}</p></div>
              ))}
            </div>
          </div>
        </div>
      </Band>

      <Band c="cobalt" tiles>
        <Head title="Morning people and night owls" lead="Some ingredients only work at one end of the day. These lists come from the library." />
        <div className="pair">
          <article className="pcard"><Pic name="scene-am" ratio="r-pano" alt="Morning window" /><div className="pcard-b"><h3 className="h3"><LuSun /> Morning only</h3><div className="row">{by("AM").map((n) => <span key={n} className="chip c-yellow">{n}</span>)}</div><p className="small grey">Sunscreens and antioxidants that work with daylight.</p></div></article>
          <article className="pcard"><Pic name="scene-pm" ratio="r-pano" alt="Night window" /><div className="pcard-b"><h3 className="h3"><LuMoon /> Night only</h3><div className="row">{by("PM").map((n) => <span key={n} className="chip c-lilac">{n}</span>)}</div><p className="small grey">Stronger actives and rich creams that are better away from the sun.</p></div></article>
        </div>
      </Band>

      <Band c="peach">
        <div className="duo top">
          <div>
            <h2 className="h2">The eight allergy tags</h2>
            <p className="lead mt-s">Every ingredient in the library is tagged. Tick a tag in your questionnaire and everything carrying it disappears from your routine.</p>
            <Pic name="feat-allergy" ratio="r-wide" r={-3} float="c" className="mt-l" alt="A shield blocking allergens" />
          </div>
          <div className="pair">
            {TAGS.map(([t, d], i) => <div key={t} className={`box flat tight c-${["white", "yellow", "white", "mint", "pink", "white", "sky", "white"][i]}`}><h3 className="h4">{t}</h3><p className="small" style={{ margin: "6px 0 0" }}>{d}</p></div>)}
          </div>
        </div>
        <div className="tipb mt-l"><LuTriangleAlert /><p>This library is for learning. Patch test new products, follow the label, and ask a dermatologist about prescription treatments.</p></div>
      </Band>

      <BigCTA title="Let the engine read the labels for you." lead="It checks your allergies, your skin type and every clash in the library, then gives you the short list." />
    </>
  );
}
