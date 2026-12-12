const PRIORITY = {
  tinggi: { label: 'Tinggi', tone: 'red' },
  sedang: { label: 'Sedang', tone: 'yellow' },
  rendah: { label: 'Rendah', tone: 'green' },
};

export function Badge({ tone = 'red', children }) {
  return (
    <span className={`badge badge-${tone}`}>
      <span className="badge-dot" />
      {children}
    </span>
  );
}

export function PriorityBadge({ priority }) {
  const config = PRIORITY[priority] ?? PRIORITY.rendah;
  return <Badge tone={config.tone}>{config.label}</Badge>;
}
