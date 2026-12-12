export default function StatCard({ label, mobileLabel, value, hint, mobileHint, wide = false }) {
  return (
    <div className={`stat-card${wide ? ' stat-card-wide' : ''}`}>
      <span className="stat-label">
        <span className="desktop-only">{label}</span>
        <span className="mobile-only">{mobileLabel ?? label}</span>
      </span>
      <strong className="stat-value">{value}</strong>
      <span className="stat-hint">
        <span className="desktop-only">{hint}</span>
        <span className="mobile-only">{mobileHint ?? hint}</span>
      </span>
    </div>
  );
}
