// Privacy policy and terms of use.
import { LuCamera, LuEyeOff, LuTrash2, LuLock, LuBan, LuUserCheck, LuInfo } from "react-icons/lu";
import { Band, BigCTA, Go, Head, Marquee, Pic, Sticker } from "../components/kit.jsx";
import { Link } from "../router.jsx";

const SECTIONS = [
  ["What we collect", ["Your name, your email and a hashed version of your password. The password itself is never stored.", "The questionnaire answers you choose to give.", "Selfies, only when you tick the consent box.", "The analyses and routines made for you, with their dates."]],
  ["How we use it", ["To analyse your skin and build your routine.", "To show you your own history.", "To keep accounts secure, for example by locking an account after three wrong passwords."]],
  ["What we never do", ["Sell or share your data with brands or advertisers.", "Use a photo without your consent.", "Show your photos or routines to other users.", "Try to identify who is in a photo."]],
  ["Your controls", ["Delete all your photos from the Privacy tab in your dashboard.", "Delete your account, with all answers, analyses, routines and photos.", "Send a privacy request from the contact page."]],
  ["Security", ["Passwords are hashed with bcrypt.", "Sessions use signed tokens that expire after 8 hours.", "The live site runs over HTTPS with an encrypted connection to the database."]],
];
const TERMS = [
  "SkinAI gives cosmetic guidance only. It is not a medical device and does not diagnose, treat or cure any condition.",
  "Patch test new products and follow their labels. Stop using anything that irritates your skin.",
  "See a qualified dermatologist for painful, severe or changing skin problems.",
  "SkinAI is a university final year project, provided as it is for demonstration and learning.",
  "Do not upload photos of other people without their permission.",
];
const slug = (t) => t.replace(/\W+/g, "-").toLowerCase();

export default function Privacy() {
  const jump = (id) => document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
  return (
    <>
      <Band first c="cobalt" tiles>
        <div className="hero-grid">
          <div>
            <Sticker c="yellow" r={-3}>Last updated December 2026</Sticker>
            <h1 className="h1 mt-s">Your face is yours. Here is how we treat it.</h1>
            <p className="lead">The short version: we ask before using a photo, we show your data to nobody, and you can delete everything yourself.</p>
            <div className="row"><button className="btn btn-yellow btn-lg" onClick={() => jump("policy")}>Read the full policy</button><Go to="/contact" c="ghost" lg>Make a privacy request</Go></div>
          </div>
          <div className="collage">
            <Pic name="priv-hero" float="a" r={-3} className="co-a" alt="A padlock" />
            <Pic name="how-privacy" float="b" r={6} className="co-b" alt="A photo protected by a lock" />
            <Pic name="priv-control" shape="round" float="c" className="co-c" alt="Toggle switches" />
            <Sticker c="mint" r={-8} float="b" big style={{ left: "2%", bottom: "8%", zIndex: 5 }}>consent first</Sticker>
          </div>
        </div>
      </Band>

      <Marquee c="yellow" items={["consent first", "no selling data", "no face recognition", "delete any time", "hashed passwords"]} />

      <Band>
        <Head title="The policy in six sentences" />
        <div className="trio">
          {[[LuCamera, "We ask first", "No photo is processed until you tick the consent box.", "yellow"], [LuEyeOff, "Only you see it", "Your photos, answers and routines are shown to you and nobody else.", "pink"], [LuBan, "Nothing is sold", "No brands, no advertisers, no data deals.", "mint"],
            [LuUserCheck, "No face recognition", "The system finds a face to crop it. It does not work out whose face it is.", "sky"], [LuTrash2, "You hold the delete button", "Remove your photos, or your whole account, from your dashboard.", "lilac"], [LuLock, "Passwords are hashed", "We could not read your password even if we wanted to.", "peach"]].map(([Icon, t, d, c]) => (
            <div key={t} className="box hov"><span className={`ico c-${c}`}><Icon /></span><h3 className="h3 mt-s">{t}</h3><p>{d}</p></div>
          ))}
        </div>
      </Band>

      <Band c="pink">
        <Head title="The life of one selfie" lead="From the moment you choose it to the moment you delete it." />
        <div className="quad">
          {[["priv-consent", "You agree", "You tick the consent box and choose a photo."], ["how-crop", "It is checked and cropped", "Quality checks run, then the face area is cropped to 224 by 224 pixels."], ["priv-store", "It is stored with your account", "The result goes into the database. The photo file stays under your account until you delete it."], ["priv-delete", "You delete it", "One button removes every photo. Another removes the whole account."]].map(([p, t, d], i) => (
            <article key={t} className="pcard hov"><Pic name={p} ratio="r-sq" alt={t} /><div className="pcard-b"><span className="num">{i + 1}</span><h3 className="h3">{t}</h3><p className="small">{d}</p></div></article>
          ))}
        </div>
      </Band>

      <Band c="white" id="policy">
        <div className="legal">
          <nav className="legal-nav" aria-label="Policy sections">
            {SECTIONS.map(([t]) => <button key={t} onClick={() => jump(slug(t))}>{t}</button>)}
            <button onClick={() => jump("terms")}>Terms of use</button>
          </nav>
          <div className="prose">
            <div className="tipb" style={{ marginTop: 0 }}><LuInfo /><p>This policy applies to the SkinAI web application. It is written to be read, so it is short.</p></div>
            {SECTIONS.map(([t, items]) => <div key={t} id={slug(t)}><h2>{t}</h2><ul>{items.map((x) => <li key={x}>{x}</li>)}</ul></div>)}
            <h2 id="terms">Terms of use</h2>
            <ol>{TERMS.map((x) => <li key={x}>{x}</li>)}</ol>
            <p>Questions about any of this? <Link to="/contact">Contact the team</Link>.</p>
          </div>
        </div>
      </Band>

      <Band c="yellow">
        <div className="duo">
          <div>
            <h2 className="h2">Three switches, all in your hands.</h2>
            <ul className="ticks mt-m lead"><li>Photo consent, asked every time you upload</li><li>Delete all photos, in the Privacy tab</li><li>Delete the account and everything attached to it</li></ul>
            <div className="row mt-m"><Go to="/login" c="ink">Open my dashboard</Go></div>
          </div>
          <Pic name="priv-control" ratio="r-sq" r={3} float="a" alt="A panel with three toggle switches" />
        </div>
      </Band>

      <Band c="mint">
        <div className="duo flip">
          <div>
            <h2 className="h2">How the data is protected</h2>
            <p className="lead mt-s">The same basic protections any careful web application should have.</p>
            <dl className="kv mt-m"><dt>Passwords</dt><dd>bcrypt hashing</dd><dt>Sessions</dt><dd>Signed JWT tokens, 8-hour expiry</dd><dt>Login</dt><dd>Lock for 15 minutes after 3 wrong attempts</dd><dt>Roles</dt><dd>Admin pages refuse ordinary accounts</dd><dt>Transport</dt><dd>HTTPS on the live site</dd><dt>Database</dt><dd>PostgreSQL over an encrypted connection</dd></dl>
          </div>
          <Pic name="priv-store" ratio="r-sq" r={-3} float="b" alt="A database with a padlock" />
        </div>
      </Band>

      <BigCTA title="Private by default. Useful anyway." />
    </>
  );
}
