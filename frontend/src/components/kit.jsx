// Small building blocks shared by every page: pictures, stickers, colour bands, marquee, accordion...
import { useState } from "react";
import { LuArrowRight, LuPlus } from "react-icons/lu";
import { Link } from "../router.jsx";
import { img } from "../pictures.js";

const rot = (deg) => (deg ? { "--rot": `${deg}deg` } : undefined);

export function Pic({ name, alt = "", shape = "", ratio = "", r, float, eager, className = "", children }) {
  return (
    <figure className={`pic ${shape} ${ratio} ${float ? `fl ${float}` : ""} ${className}`} style={rot(r)}>
      <img src={img(name)} alt={alt} loading={eager ? "eager" : "lazy"} />
      {children}
    </figure>
  );
}

export function Sticker({ children, c = "yellow", r, float, big, className = "", style }) {
  return <span className={`sticker c-${c} ${big ? "big" : ""} ${float ? `fl ${float}` : ""} ${className}`} style={{ ...rot(r), ...style }}>{children}</span>;
}

export function Band({ c = "tile", tiles, first, className = "", id, children, wrap = "" }) {
  return (
    <section id={id} className={`band c-${c} ${tiles ? "tiles" : ""} ${first ? "first" : ""} ${className}`}>
      <div className={`wrap ${wrap}`}>{children}</div>
    </section>
  );
}

export function Head({ title, lead, center, children }) {
  return (
    <header className={`head ${center ? "center" : ""}`}>
      <h2 className="h2">{title}</h2>
      {lead && <p className="lead">{lead}</p>}
      {children}
    </header>
  );
}

export const Star = ({ fill = "currentColor" }) => (
  <svg viewBox="-32 -32 64 64" aria-hidden="true"><path d="M0-30Q4-4 30 0Q4 4 0 30Q-4 4-30 0Q-4-4 0-30Z" fill={fill} stroke="#15163a" strokeWidth="3" strokeLinejoin="round" /></svg>
);

export function Marquee({ items, c = "cobalt" }) {
  const run = items.map((t) => <span key={t}>{t}<Star fill={c === "cobalt" ? "#fff" : "#ff5c4d"} /></span>);
  return (
    <div className={`marq c-${c}`} aria-hidden="true">
      <div className="marq-track"><span>{run}</span><span>{run}</span></div>
    </div>
  );
}

// Round badge with text running around it, turning slowly.
export function Spin({ text, c = "#ffd23f", children, className = "", style }) {
  const id = `sp-${text.length}-${text.charCodeAt(0)}`;
  return (
    <div className={`spinb ${className}`} style={style} aria-hidden="true">
      <svg viewBox="0 0 140 140" className="spin">
        <circle cx="70" cy="70" r="67" fill={c} stroke="#15163a" strokeWidth="3" />
        <path id={id} d="M70 70m-50 0a50 50 0 1 1 100 0a50 50 0 1 1-100 0" fill="none" />
        <text fontFamily="Bricolage, Arial, sans-serif" fontWeight="700" fontSize="14.5" letterSpacing="2.2" fill="#15163a"><textPath href={`#${id}`}>{text}</textPath></text>
      </svg>
      <div className="mid">{children}</div>
    </div>
  );
}

const BUB = [[6, 34, 9, 0], [17, 18, 12, 3], [29, 46, 10, 6], [41, 22, 14, 1], [53, 30, 11, 8], [64, 16, 9, 4], [74, 40, 13, 2], [85, 24, 10, 7], [93, 34, 12, 5]];
export function Bubbles({ dark }) {
  return (
    <div className={`bubbles ${dark ? "dark" : ""}`} aria-hidden="true">
      {BUB.map(([left, size, dur, delay]) => <i key={left} style={{ left: `${left}%`, width: size, height: size, animationDuration: `${dur}s`, animationDelay: `-${delay}s` }} />)}
    </div>
  );
}

// Hand-drawn arrow with a handwritten note.
export function Note({ children, className = "", style, flip }) {
  return (
    <div className={`hand deco ${className}`} style={style}>
      {children}
      <svg width="70" height="46" viewBox="0 0 70 46" style={{ display: "block", transform: flip ? "scaleX(-1)" : "none", marginLeft: flip ? 0 : 30 }} aria-hidden="true">
        <path d="M4 6C22 4 44 14 54 38M54 38l-13-5M54 38l4-14" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    </div>
  );
}

export function Accordion({ items, first = 0 }) {
  const [open, setOpen] = useState(first);
  return (
    <div className="acc">
      {items.map(([q, a], i) => (
        <div key={q} className={`acc-i ${open === i ? "open" : ""}`}>
          <button className="acc-q" onClick={() => setOpen(open === i ? -1 : i)} aria-expanded={open === i}>
            <span>{q}</span><span className="pm"><LuPlus /></span>
          </button>
          {open === i && <div className="acc-a pop"><p>{a}</p></div>}
        </div>
      ))}
    </div>
  );
}

export function Tabs({ items, value, onChange }) {
  return (
    <div className="tabs" role="tablist">
      {items.map(([v, label]) => <button key={v} role="tab" aria-selected={value === v} className={`tab ${value === v ? "on" : ""}`} onClick={() => onChange(v)}>{label}</button>)}
    </div>
  );
}

export const Go = ({ to, children, c = "blue", lg, className = "" }) => (
  <Link to={to} className={`btn btn-${c} ${lg ? "btn-lg" : ""} ${className}`}>{children} <LuArrowRight /></Link>
);

export const Yes = () => <span className="yes" aria-label="yes">✓</span>;
export const No = () => <span className="no" aria-label="no">–</span>;

// Big closing call-to-action used at the end of every page.
export function BigCTA({ title = "Find out what your skin actually needs.", lead = "Create an account, answer ten questions, take one selfie. Your routine is ready before your tea goes cold.", c = "coral" }) {
  return (
    <section className={`band cta c-${c}`}>
      <Bubbles dark />
      <Sticker c="white" r={-8} float="b" style={{ left: "8%", top: "22%" }}>no brand deals</Sticker>
      <Sticker c="yellow" r={7} float="c" style={{ right: "9%", top: "30%" }}>takes ~5 minutes</Sticker>
      <Sticker c="mint" r={5} float="a" style={{ left: "14%", bottom: "26%" }}>delete your data any time</Sticker>
      <Pic name="hero-texture" shape="round" float="a" r={8} className="sm" alt="" />
      <div className="wrap rel">
        <h2 className="h1">{title}</h2>
        <p className="lead">{lead}</p>
        <div className="row">
          <Go to="/register" c="ink" lg>Get my routine free</Go>
          <Link to="/how-it-works" className="btn btn-lg">See how it works</Link>
        </div>
      </div>
    </section>
  );
}
