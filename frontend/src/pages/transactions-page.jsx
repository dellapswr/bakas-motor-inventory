import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { listItems } from '../api/items.js';
import { createTransaction } from '../api/transactions.js';
import Combobox from '../components/combobox.jsx';
import Icon from '../components/icons.jsx';
import NumberInput from '../components/number-input.jsx';
import PageHeader from '../components/page-header.jsx';
import { formatDateLong, formatNumber, formatRupiah, todayIso } from '../utils/format.js';

let rowCounter = 0;
const newRow = () => ({ key: ++rowCounter, itemId: null, query: '', quantity: '', totalCost: '' });

export default function TransactionsPage() {
  const [items, setItems] = useState([]);
  const [loadError, setLoadError] = useState('');
  const [type, setType] = useState('IN');
  const [date, setDate] = useState(todayIso);
  const [rows, setRows] = useState(() => [newRow()]);
  const [errors, setErrors] = useState({});
  const [submitError, setSubmitError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const resultRef = useRef(null);

  const loadItems = useCallback(async () => {
    try {
      setItems(await listItems());
      setLoadError('');
    } catch (error) {
      setLoadError(error.message);
    }
  }, []);

  useEffect(() => {
    loadItems();
  }, [loadItems]);

  useEffect(() => {
    if (result) resultRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, [result]);

  const itemsById = useMemo(() => new Map(items.map((item) => [item.id, item])), [items]);
  const usedIds = new Set(rows.map((row) => row.itemId).filter(Boolean));
  const isIn = type === 'IN';
  const typeWord = isIn ? 'masuk' : 'keluar';

  const updateRow = (key, patch) => {
    setRows((current) => current.map((row) => (row.key === key ? { ...row, ...patch } : row)));
    setErrors((current) => ({ ...current, [key]: undefined }));
  };

  const reset = () => {
    setRows([newRow()]);
    setErrors({});
    setSubmitError('');
  };

  const changeType = (next) => {
    if (next === type) return;
    setType(next);
    setErrors({});
    setSubmitError('');
    setResult(null);
  };

  const validate = () => {
    const found = {};
    rows.forEach((row) => {
      const rowErrors = {};
      const item = itemsById.get(row.itemId);
      if (!item) rowErrors.item = 'Pilih barang dari daftar.';
      if (!row.quantity || Number(row.quantity) < 1) rowErrors.quantity = 'Minimal 1.';
      else if (!isIn && item && Number(row.quantity) > item.stock) {
        rowErrors.quantity = `Stok hanya ${formatNumber(item.stock)}.`;
      }
      if (isIn && row.totalCost === '') rowErrors.totalCost = 'Wajib diisi.';
      if (Object.keys(rowErrors).length > 0) found[row.key] = rowErrors;
    });
    return found;
  };

  const onSubmit = async (event) => {
    event.preventDefault();
    if (submitting) return;
    const found = validate();
    setErrors(found);
    if (Object.keys(found).length > 0) return;

    // Simpan kondisi sebelum transaksi untuk menampilkan perubahan stok dan harga modal.
    const before = new Map(items.map((item) => [item.id, { stock: item.stock, costPrice: item.cost_price }]));

    setSubmitting(true);
    setSubmitError('');
    try {
      const data = await createTransaction({
        type,
        transactionDate: date,
        items: rows.map((row) => ({
          itemId: row.itemId,
          quantity: Number(row.quantity),
          totalCost: Number(row.totalCost || 0),
        })),
      });
      setResult({
        type: data.type,
        date: data.transaction_date,
        rows: data.transactions.map((entry) => ({
          id: entry.id,
          name: entry.item_name,
          oldStock: before.get(entry.item_id)?.stock,
          newStock: entry.updated_stock,
          oldCost: before.get(entry.item_id)?.costPrice,
          newCost: entry.updated_cost_price,
          totalCost: entry.total_cost,
        })),
      });
      reset();
      loadItems();
    } catch (error) {
      setSubmitError(error.message);
    } finally {
      setSubmitting(false);
    }
  };

  const dismissResult = () => setResult(null);
  const resultIsIn = result?.type === 'IN';

  return (
    <div className={`page${result ? ' has-result' : ''}`}>
      <PageHeader
        title="Transaksi Stok"
        mobileTitle={result ? 'Hasil Transaksi' : 'Transaksi'}
        subtitle="Catat beberapa barang masuk atau keluar sekaligus dalam satu formulir."
        mobileSubtitle={
          result ? `Barang ${resultIsIn ? 'masuk' : 'keluar'} · ${formatDateLong(result.date)}` : 'Catat barang masuk atau keluar'
        }
      />

      {loadError && (
        <div className="alert alert-error" role="alert">
          {loadError}{' '}
          <button type="button" className="link-btn" onClick={loadItems}>
            Coba lagi
          </button>
        </div>
      )}

      <form className="card form-card" onSubmit={onSubmit} noValidate>
        <div className="tx-top">
          <div className="field">
            <span className="field-label" id="tx-type-label">
              Jenis Transaksi
            </span>
            <div className="segmented" role="group" aria-labelledby="tx-type-label">
              <button
                type="button"
                className={`segment${isIn ? ' active' : ''}`}
                aria-pressed={isIn}
                onClick={() => changeType('IN')}
              >
                Barang Masuk<span className="desktop-only"> (IN)</span>
              </button>
              <button
                type="button"
                className={`segment${!isIn ? ' active' : ''}`}
                aria-pressed={!isIn}
                onClick={() => changeType('OUT')}
              >
                Barang Keluar<span className="desktop-only"> (OUT)</span>
              </button>
            </div>
          </div>
          <div className="field tx-date">
            <label htmlFor="tx-date">Tanggal Transaksi</label>
            <input
              id="tx-date"
              type="date"
              className="input"
              value={date}
              max="9999-12-31"
              onChange={(event) => setDate(event.target.value)}
              required
            />
          </div>
        </div>

        <p className="alert alert-info">
          <Icon name="alert" size={16} />
          <span className="desktop-only">
            Satu formulir hanya untuk satu jenis transaksi. Semua barang di bawah akan dicatat sebagai barang {typeWord}.
          </span>
          <span className="mobile-only">Satu formulir hanya untuk satu jenis transaksi.</span>
        </p>

        {submitError && (
          <p className="alert alert-error" role="alert">
            {submitError}
          </p>
        )}

        <div className={`tx-rows${isIn ? ' tx-in' : ' tx-out'}`}>
          <div className="tx-head" aria-hidden="true">
            <span>Barang</span>
            <span>Jumlah</span>
            {isIn && <span>Total Biaya (Rp)</span>}
            <span />
          </div>

          {rows.map((row, index) => {
            const rowErrors = errors[row.key] ?? {};
            const options = items.map((item) => ({
              value: item.id,
              label: item.name,
              hint: `Stok ${formatNumber(item.stock)} ${item.unit}`,
              disabled: usedIds.has(item.id) && item.id !== row.itemId,
            }));
            return (
              <div className="tx-row" key={row.key}>
                <span className="tx-row-title mobile-only">Barang {index + 1}</span>

                <div className="field tx-item">
                  <label htmlFor={`tx-item-${row.key}`} className="mobile-only">
                    Nama Barang
                  </label>
                  <Combobox
                    id={`tx-item-${row.key}`}
                    value={row.query}
                    onChange={(text) => updateRow(row.key, { query: text, itemId: null })}
                    onSelect={(option) => updateRow(row.key, { query: option.label, itemId: option.value })}
                    options={options}
                    placeholder="Cari nama barang"
                    invalid={Boolean(rowErrors.item)}
                  />
                  {rowErrors.item && <span className="field-error">{rowErrors.item}</span>}
                </div>

                <div className="field tx-qty">
                  <label htmlFor={`tx-qty-${row.key}`} className="mobile-only">
                    Jumlah
                  </label>
                  <NumberInput
                    id={`tx-qty-${row.key}`}
                    value={row.quantity}
                    onChange={(value) => updateRow(row.key, { quantity: value })}
                    placeholder="0"
                    invalid={Boolean(rowErrors.quantity)}
                  />
                  {rowErrors.quantity && <span className="field-error">{rowErrors.quantity}</span>}
                </div>

                {isIn && (
                  <div className="field tx-cost">
                    <label htmlFor={`tx-cost-${row.key}`} className="mobile-only">
                      Total Biaya (Rp)
                    </label>
                    <NumberInput
                      id={`tx-cost-${row.key}`}
                      value={row.totalCost}
                      onChange={(value) => updateRow(row.key, { totalCost: value })}
                      placeholder="0"
                      invalid={Boolean(rowErrors.totalCost)}
                    />
                    {rowErrors.totalCost && <span className="field-error">{rowErrors.totalCost}</span>}
                  </div>
                )}

                <button
                  type="button"
                  className="icon-btn tx-remove"
                  onClick={() => setRows((current) => current.filter((entry) => entry.key !== row.key))}
                  disabled={rows.length === 1}
                  aria-label={`Hapus barang ${index + 1}`}
                >
                  <Icon name="close" size={20} />
                </button>
              </div>
            );
          })}
        </div>

        <button type="button" className="btn btn-soft tx-add" onClick={() => setRows((current) => [...current, newRow()])}>
          + Tambah Barang
        </button>

        <div className="form-actions">
          <button type="button" className="btn btn-secondary desktop-only" onClick={reset} disabled={submitting}>
            Reset
          </button>
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? 'Menyimpan…' : `Simpan Barang ${isIn ? 'Masuk' : 'Keluar'}`}
          </button>
        </div>
      </form>

      {result && (
        <section className="card result-card" ref={resultRef} aria-live="polite">
          <div className="result-head">
            <h2 className="section-title desktop-only">Hasil Transaksi</h2>
            <span className="result-badge">
              <span className="result-badge-dot" />
              <span className="desktop-only">Berhasil disimpan</span>
              <span className="mobile-only">Berhasil</span>
            </span>
            <span className="result-note-mobile mobile-only">Transaksi tersimpan, stok diperbarui.</span>
          </div>

          <table className="table result-table desktop-only">
            <thead>
              <tr>
                <th>Barang</th>
                <th>Stok Terbaru</th>
                <th>{resultIsIn ? 'Harga Modal Rata-rata Baru' : 'Total Biaya (Jumlah × Harga Modal)'}</th>
              </tr>
            </thead>
            <tbody>
              {result.rows.map((row) => (
                <tr key={row.id}>
                  <td className="cell-name">{row.name}</td>
                  <td>
                    {row.oldStock !== undefined ? `${formatNumber(row.oldStock)} → ` : ''}
                    {formatNumber(row.newStock)}
                  </td>
                  <td className={resultIsIn ? 'cost-change' : ''}>
                    {resultIsIn
                      ? `${row.oldCost !== undefined ? `${formatRupiah(row.oldCost)} → ` : ''}${formatRupiah(row.newCost)}`
                      : formatRupiah(row.totalCost)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          <ul className="result-cards mobile-only">
            {result.rows.map((row) => (
              <li key={row.id} className="result-item">
                <strong>{row.name}</strong>
                <span className="result-grid">
                  <span>
                    <small>Stok terbaru</small>
                    <b>
                      {row.oldStock !== undefined ? `${formatNumber(row.oldStock)} → ` : ''}
                      {formatNumber(row.newStock)}
                    </b>
                  </span>
                  <span>
                    <small>{resultIsIn ? 'Harga modal rata-rata baru' : 'Total biaya'}</small>
                    <b className={resultIsIn ? 'cost-change' : ''}>
                      {resultIsIn
                        ? `${row.oldCost !== undefined ? `${formatRupiah(row.oldCost)} → ` : ''}${formatRupiah(row.newCost)}`
                        : formatRupiah(row.totalCost)}
                    </b>
                  </span>
                </span>
              </li>
            ))}
          </ul>

          <p className="result-footnote">
            {resultIsIn
              ? 'Harga modal dihitung ulang dengan metode rata-rata tertimbang (Weighted Average Costing).'
              : 'Harga modal rata-rata tidak berubah pada transaksi barang keluar.'}
          </p>

          <div className="result-actions mobile-only">
            <button type="button" className="btn btn-primary btn-block" onClick={dismissResult}>
              Catat Transaksi Lagi
            </button>
            <Link to="/inventaris" className="btn btn-secondary btn-block">
              Lihat Inventaris
            </Link>
          </div>
        </section>
      )}
    </div>
  );
}
