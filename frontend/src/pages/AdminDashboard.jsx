// Administrator side: UC-09 ingredient knowledge base, UC-10 users, change log.
import { useEffect, useState } from "react";
import { api } from "../api.js";
import { Alert, Button, Card, formatDate } from "../components/ui.jsx";

const CONCERNS = ["acne", "dryness", "pigmentation", "oiliness", "sensitivity", "general"];
const SKIN_TYPES = ["oily", "dry", "normal", "combination"];
const BLANK = { name: "", category: "treatment", function: "", concerns: [], skin_types: [...SKIN_TYPES],
  allergy_tags: [], conflicts: [], time_of_day: "AM/PM", strength: "gentle" };

export default function AdminDashboard() {
  const [tab, setTab] = useState("ingredients");
  const [stats, setStats] = useState(null);
  const refreshStats = () => api("/api/admin/stats").then(setStats);
  useEffect(() => { refreshStats(); }, []);

  return (
    <div className="page">
      <div className="dash-hero">
        <div><span className="eyebrow">Administrator</span><h1>Admin dashboard</h1><p className="muted">Manage the ingredient knowledge base, users and website messages.</p></div>
      </div>
      {stats && (
        <div className="stats">
          {[["Users", stats.users], ["Ingredients", stats.ingredients], ["Analyses", stats.analyses], ["Routines", stats.routines], ["Unread messages", stats.messages], ["Subscribers", stats.subscribers]].map(([k, v]) => (
            <div key={k} className="stat"><span>{v}</span>{k}</div>
          ))}
        </div>
      )}
      <nav className="steps">
        {[["ingredients", "Ingredient knowledge base"], ["users", "Users"], ["messages", "Messages"], ["subscribers", "Newsletter"], ["log", "Change log"]].map(([k, l]) => (
          <button key={k} className={tab === k ? "active" : ""} onClick={() => setTab(k)}>{l}</button>
        ))}
      </nav>
      {tab === "ingredients" && <Ingredients onChange={refreshStats} />}
      {tab === "users" && <Users />}
      {tab === "messages" && <Messages onChange={refreshStats} />}
      {tab === "subscribers" && <Subscribers />}
      {tab === "log" && <ChangeLog />}
    </div>
  );
}

function Ingredients({ onChange }) {
  const [items, setItems] = useState([]);
  const [allergyOptions, setAllergyOptions] = useState({});
  const [editing, setEditing] = useState(null);      // null = closed, {} = new, {...id} = edit
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [filter, setFilter] = useState("");

  const load = () => api("/api/admin/ingredients").then(setItems);
  useEffect(() => { load(); api("/api/options").then((r) => setAllergyOptions(r.allergies)); }, []);

  const toggle = (key, value) => setEditing({ ...editing,
    [key]: editing[key].includes(value) ? editing[key].filter((x) => x !== value) : [...editing[key], value] });

  async function save() {
    setError(""); setBusy(true);
    const { id, ...body } = editing;
    try {
      await api(id ? `/api/admin/ingredients/${id}` : "/api/admin/ingredients", { method: id ? "PUT" : "POST", body });
      setMsg(id ? `Updated ${body.name}.` : `Added ${body.name}.`);
      setEditing(null); load(); onChange();
    } catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }

  async function remove(item) {
    if (!window.confirm(`Delete "${item.name}" from the knowledge base?`)) return;
    try { setMsg((await api(`/api/admin/ingredients/${item.id}`, { method: "DELETE" })).message); load(); onChange(); }
    catch (e) { setError(e.message); }
  }

  const shown = items.filter((i) => (i.name + i.category + i.concerns.join(" ")).toLowerCase().includes(filter.toLowerCase()));

  return (
    <Card title={`Ingredients (${items.length})`} subtitle="The recommendation engine uses only these entries."
      actions={<Button onClick={() => { setEditing({ ...BLANK }); setError(""); }}>+ Add ingredient</Button>}>
      <Alert kind="success">{msg}</Alert>
      {editing && (
        <div className="editor">
          <h3>{editing.id ? "Edit ingredient" : "New ingredient"}</h3>
          <div className="grid2">
            <label>Name<input value={editing.name} onChange={(e) => setEditing({ ...editing, name: e.target.value })} /></label>
            <label>Category
              <select value={editing.category} onChange={(e) => setEditing({ ...editing, category: e.target.value })}>
                {["cleanser", "treatment", "moisturizer", "sunscreen"].map((c) => <option key={c}>{c}</option>)}
              </select>
            </label>
          </div>
          <label>What it does<input value={editing.function} onChange={(e) => setEditing({ ...editing, function: e.target.value })} /></label>
          <div className="grid2">
            <label>Time of day
              <select value={editing.time_of_day} onChange={(e) => setEditing({ ...editing, time_of_day: e.target.value })}>
                {["AM", "PM", "AM/PM"].map((c) => <option key={c}>{c}</option>)}
              </select>
            </label>
            <label>Strength
              <select value={editing.strength} onChange={(e) => setEditing({ ...editing, strength: e.target.value })}>
                <option value="gentle">gentle</option><option value="active">active (strong)</option>
              </select>
            </label>
          </div>
          <h4>Concerns it treats</h4>
          <div className="checks">{CONCERNS.map((c) => (
            <label key={c} className={`check ${editing.concerns.includes(c) ? "selected" : ""}`}><input type="checkbox" checked={editing.concerns.includes(c)} onChange={() => toggle("concerns", c)} />{c}</label>))}</div>
          <h4>Suitable skin types</h4>
          <div className="checks">{SKIN_TYPES.map((c) => (
            <label key={c} className={`check ${editing.skin_types.includes(c) ? "selected" : ""}`}><input type="checkbox" checked={editing.skin_types.includes(c)} onChange={() => toggle("skin_types", c)} />{c}</label>))}</div>
          <h4>Allergy tags</h4>
          <div className="checks">{Object.entries(allergyOptions).map(([k, l]) => (
            <label key={k} className={`check ${editing.allergy_tags.includes(k) ? "selected" : ""}`}><input type="checkbox" checked={editing.allergy_tags.includes(k)} onChange={() => toggle("allergy_tags", k)} />{l}</label>))}</div>
          <h4>Do not combine with</h4>
          <div className="checks">{items.filter((i) => i.id !== editing.id && i.category === "treatment").map((i) => (
            <label key={i.id} className={`check ${editing.conflicts.includes(i.name) ? "selected" : ""}`}><input type="checkbox" checked={editing.conflicts.includes(i.name)} onChange={() => toggle("conflicts", i.name)} />{i.name}</label>))}</div>
          <Alert kind="error">{error}</Alert>
          <div className="row"><Button busy={busy} onClick={save}>Save</Button><Button variant="ghost" onClick={() => setEditing(null)}>Cancel</Button></div>
        </div>
      )}
      <input className="search-input" placeholder="Search ingredients..." value={filter} onChange={(e) => setFilter(e.target.value)} />
      <div className="table-wrap">
        <table>
          <thead><tr><th>Name</th><th>Category</th><th>Concerns</th><th>Time</th><th>Allergy tags</th><th></th></tr></thead>
          <tbody>
            {shown.map((i) => (
              <tr key={i.id}>
                <td><b>{i.name}</b><div className="tiny muted">{i.function}</div></td>
                <td>{i.category}{i.strength === "active" && <span className="tag tag-active">active</span>}</td>
                <td>{i.concerns.join(", ")}</td>
                <td>{i.time_of_day}</td>
                <td>{i.allergy_tags.join(", ") || "–"}</td>
                <td className="actions">
                  <button className="link" onClick={() => { setEditing({ ...i }); setError(""); window.scrollTo(0, 0); }}>Edit</button>
                  <button className="link danger" onClick={() => remove(i)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}

function Users() {
  const [users, setUsers] = useState([]);
  const [error, setError] = useState("");
  const load = () => api("/api/admin/users").then(setUsers);
  useEffect(() => { load(); }, []);
  async function toggle(u) {
    setError("");
    try { await api(`/api/admin/users/${u.id}`, { method: "PATCH", body: { is_active: !u.is_active } }); load(); }
    catch (e) { setError(e.message); }
  }
  return (
    <Card title={`Users (${users.length})`} subtitle="Deactivated users cannot log in.">
      <Alert kind="error">{error}</Alert>
      <div className="table-wrap">
        <table>
          <thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Analyses</th><th>Joined</th><th>Status</th></tr></thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id}>
                <td>{u.name}</td><td>{u.email}</td>
                <td><span className={`tag ${u.role === "admin" ? "tag-admin" : ""}`}>{u.role}</span></td>
                <td>{u.analyses}</td><td>{formatDate(u.created_at)}</td>
                <td>{u.role === "admin" ? "Active" : (
                  <button className={`link ${u.is_active ? "danger" : ""}`} onClick={() => toggle(u)}>{u.is_active ? "Deactivate" : "Activate"}</button>
                )}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}

function ChangeLog() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api("/api/admin/change-log").then(setRows); }, []);
  return (
    <Card title="Change log" subtitle="Every admin change is recorded.">
      {rows.length === 0 && <div className="empty">No changes yet</div>}
      {rows.map((r, i) => (
        <div key={i} className="hist"><b>{r.action}</b>: {r.item}<div className="tiny muted">{formatDate(r.created_at)} · {r.admin}</div></div>
      ))}
    </Card>
  );
}

function Messages({ onChange }) {
  const [rows, setRows] = useState([]);
  const load = () => api("/api/admin/messages").then(setRows);
  useEffect(() => { load(); }, []);
  async function mark(m) { await api(`/api/admin/messages/${m.id}`, { method: "PATCH", body: { is_read: !m.is_read } }); load(); onChange(); }
  async function del(m) { if (!window.confirm("Delete this message?")) return; await api(`/api/admin/messages/${m.id}`, { method: "DELETE" }); load(); onChange(); }
  return (
    <Card title="Contact messages" subtitle="Messages sent from the website Contact page.">
      {rows.length === 0 && <div className="empty">No messages yet</div>}
      {rows.map((m) => (
        <div key={m.id} className={`msg ${m.is_read ? "" : "msg-unread"}`}>
          <div className="msg-head">
            <div><b>{m.name}</b> <span className="muted">&lt;{m.email}&gt;</span> <span className="tag">{m.topic}</span></div>
            <span className="tiny muted">{formatDate(m.created_at)}</span>
          </div>
          <p>{m.message}</p>
          <div className="row-actions">
            <button className="btn btn-ghost btn-sm" onClick={() => mark(m)}>{m.is_read ? "Mark unread" : "Mark read"}</button>
            <a className="btn btn-ghost btn-sm" href={`mailto:${m.email}`}>Reply by email</a>
            <button className="btn btn-danger btn-sm" onClick={() => del(m)}>Delete</button>
          </div>
        </div>
      ))}
    </Card>
  );
}

function Subscribers() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api("/api/admin/subscribers").then(setRows); }, []);
  return (
    <Card title="Newsletter subscribers" subtitle={`${rows.length} subscriber(s) from the website footer form.`}>
      {rows.length === 0 && <div className="empty">No subscribers yet</div>}
      {rows.length > 0 && (
        <div className="table-wrap"><table>
          <thead><tr><th>#</th><th>Email</th><th>Subscribed</th></tr></thead>
          <tbody>{rows.map((r, i) => <tr key={r.id}><td>{i + 1}</td><td>{r.email}</td><td>{formatDate(r.created_at)}</td></tr>)}</tbody>
        </table></div>
      )}
    </Card>
  );
}
