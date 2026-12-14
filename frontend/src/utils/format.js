const numberFormat = new Intl.NumberFormat('id-ID');

export function formatNumber(value) {
  return numberFormat.format(Number(value) || 0);
}

export function formatRupiah(value) {
  return `Rp ${numberFormat.format(Math.round(Number(value) || 0))}`;
}

// Tanggal lokal (bukan UTC) agar tidak bergeser sehari di zona WITA.
export function todayIso() {
  const now = new Date();
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  return `${now.getFullYear()}-${month}-${day}`;
}

export function formatDateLong(iso) {
  if (!iso) return '';
  const [year, month, day] = iso.split('-').map(Number);
  return new Intl.DateTimeFormat('id-ID', { day: 'numeric', month: 'long', year: 'numeric' }).format(
    new Date(year, month - 1, day),
  );
}

export function getInitials(name = '') {
  const parts = name.trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) return '?';
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[1][0]).toUpperCase();
}

export function roleLabel(role) {
  return role === 'owner' ? 'Pemilik Bengkel' : 'Staf Bengkel';
}

export function isLowStock(item) {
  return Number(item.stock) <= Number(item.min_stock);
}
