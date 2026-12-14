import { useEffect, useMemo, useState } from 'react';
import { createRecommendations } from '../api/ai.js';
import { listItems } from '../api/items.js';
import Chatbot from '../components/chatbot.jsx';
import PageHeader from '../components/page-header.jsx';
import { PriorityBadge } from '../components/badge.jsx';
import StatCard from '../components/stat-card.jsx';
import { formatNumber, formatRupiah, todayIso } from '../utils/format.js';

const PRIORITY_ORDER = { tinggi: 0, sedang: 1, rendah: 2 };

export default function RecommendationsPage() {
  const [date, setDate] = useState(todayIso);
  const [data, setData] = useState(null);
  const [units, setUnits] = useState(new Map());
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Satuan barang tidak ikut dikirim pada respons rekomendasi, jadi diambil dari daftar barang.
  useEffect(() => {
    listItems()
      .then((items) => setUnits(new Map(items.map((item) => [item.id, item.unit]))))
      .catch(() => {});
  }, []);

  const generate = async () => {
    if (!date || loading) return;
    setLoading(true);
    setError('');
    try {
      setData(await createRecommendations(date));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const rows = useMemo(() => {
    if (!data) return [];
    return [...data.recommendations].sort(
      (a, b) =>
        (PRIORITY_ORDER[a.priority] ?? 3) - (PRIORITY_ORDER[b.priority] ?? 3) ||
        Number(b.estimated_cost) - Number(a.estimated_cost),
    );
  }, [data]);

  const fallback = data?.fallback_used === true;
  const quantityText = (row) => `${formatNumber(row.recommended_qty)} ${units.get(row.item_id) ?? ''}`.trim();

  return (
    <div className="page">
      <PageHeader
        title="Rekomendasi Restock AI"
        mobileTitle="Restock AI"
        subtitle="Saran pembelian stok berdasarkan pola penjualan dan batas stok minimum."
        mobileSubtitle="Saran pembelian stok"
      />

      <div className="ai-controls">
        <label className="date-pill">
          <span>Tanggal acuan:</span>
          <input type="date" value={date} onChange={(event) => setDate(event.target.value)} aria-label="Tanggal acuan" />
        </label>
        <button type="button" className="btn btn-accent" onClick={generate} disabled={loading || !date}>
          {loading ? 'Memproses…' : 'Buat Rekomendasi'}
        </button>
      </div>

      {error && (
        <p className="alert alert-error" role="alert">
          {error}
        </p>
      )}

      {fallback && (
        <p className="alert alert-fallback" role="status">
          <span className="fallback-dot" />
          <strong>Menggunakan Perkiraan Rata-Rata (Sederhana)</strong>
          <span>Penjelasan AI sedang tidak tersedia, angka rekomendasi tetap ditampilkan.</span>
        </p>
      )}

      {!data && !loading && !error && (
        <div className="state-box">
          Pilih tanggal acuan lalu tekan <strong>Buat Rekomendasi</strong> untuk melihat saran restock.
        </div>
      )}

      {data && (
        <>
          <div className="stat-grid">
            <StatCard
              label="Total Barang Dianalisis"
              mobileLabel="Dianalisis"
              value={formatNumber(data.summary.total_items_analyzed)}
              hint="Seluruh barang di inventaris"
              mobileHint="barang"
            />
            <StatCard
              label="Prioritas Tinggi"
              value={formatNumber(data.summary.high_priority_count)}
              hint="Perlu dipesan segera"
              mobileHint="segera dipesan"
            />
            <StatCard
              wide
              label="Estimasi Anggaran"
              value={formatRupiah(data.summary.estimated_total_budget)}
              hint="Total biaya belanja yang disarankan"
            />
          </div>

          <div className="card table-card desktop-only">
            <table className="table ai-table">
              <thead>
                <tr>
                  <th>Barang</th>
                  <th>Prioritas</th>
                  <th>{fallback ? 'Jumlah Disarankan' : 'Jumlah'}</th>
                  <th className="num">Estimasi Biaya</th>
                  {!fallback && <th>Penjelasan AI</th>}
                </tr>
              </thead>
              <tbody>
                {rows.map((row) => (
                  <tr key={row.item_id}>
                    <td className="cell-name">{row.name}</td>
                    <td>
                      <PriorityBadge priority={row.priority} />
                    </td>
                    <td>{quantityText(row)}</td>
                    <td className="num">{formatRupiah(row.estimated_cost)}</td>
                    {!fallback && <td className="cell-explain">{row.explanation ?? '—'}</td>}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <ul className="rec-cards mobile-only">
            {rows.map((row) => (
              <li key={row.item_id} className="rec-card">
                <span className="rec-card-top">
                  <strong>{row.name}</strong>
                  <PriorityBadge priority={row.priority} />
                </span>
                <span className="result-grid">
                  <span>
                    <small>Jumlah disarankan</small>
                    <b>{quantityText(row)}</b>
                  </span>
                  <span>
                    <small>Estimasi biaya</small>
                    <b>{formatRupiah(row.estimated_cost)}</b>
                  </span>
                </span>
                {!fallback && row.explanation && <p className="rec-explain">{row.explanation}</p>}
              </li>
            ))}
          </ul>
        </>
      )}

      <Chatbot />
    </div>
  );
}
