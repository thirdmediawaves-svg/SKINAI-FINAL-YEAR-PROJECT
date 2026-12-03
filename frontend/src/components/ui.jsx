// Shared UI pieces used by every page.
export function Card({ title, subtitle, children, actions }) {
  return (
    <section className="card">
      {(title || actions) && (
        <div className="card-head">
          <div>
            {title && <h2>{title}</h2>}
            {subtitle && <p className="muted">{subtitle}</p>}
          </div>
          {actions}
        </div>
      )}
      {children}
    </section>
  );
}

export function Alert({ kind = "info", children }) {
  if (!children) return null;
  return <div className={`alert alert-${kind}`}>{children}</div>;
}

export function Bar({ label, value, accent }) {
  const pct = Math.round((value || 0) * 100);
  return (
    <div className="bar-row">
      <span className="bar-label">{label}</span>
      <div className="bar-track"><div className={`bar-fill ${accent ? "bar-accent" : ""}`} style={{ width: `${pct}%` }} /></div>
      <span className="bar-value">{pct}%</span>
    </div>
  );
}

export function Choice({ name, value, options, onChange }) {
  return (
    <div className="choices">
      {options.map(([v, label]) => (
        <label key={v} className={`choice ${value === v ? "selected" : ""}`}>
          <input type="radio" name={name} value={v} checked={value === v} onChange={() => onChange(v)} />
          {label}
        </label>
      ))}
    </div>
  );
}

export function Button({ children, variant = "primary", busy, ...props }) {
  return (
    <button className={`btn btn-${variant}`} disabled={busy || props.disabled} {...props}>
      {busy ? "Please wait..." : children}
    </button>
  );
}

export const LABELS = {
  oily: "Oily", dry: "Dry", normal: "Normal", combination: "Combination",
  acne: "Acne / breakouts", dryness: "Dryness", pigmentation: "Pigmentation",
  cleanser: "Cleanse", treatment: "Treat", moisturizer: "Moisturize", sunscreen: "Protect",
};

export function formatDate(iso) {
  return new Date(iso).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}
