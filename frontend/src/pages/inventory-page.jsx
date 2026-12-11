import { useCallback, useEffect, useMemo, useState } from 'react';
import { listItems } from '../api/items.js';
import { Badge } from '../components/badge.jsx';
import Icon from '../components/icons.jsx';
import ItemFormModal from '../components/item-form-modal.jsx';
import PageHeader from '../components/page-header.jsx';
import { formatNumber, formatRupiah, isLowStock } from '../utils/format.js';

const PAGE_SIZE = 7;

export default function InventoryPage() {
  const [items, setItems] = useState([]);
  const [status, setStatus] = useState('loading');
  const [loadError, setLoadError] = useState('');
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('all');
  const [page, setPage] = useState(1);
  const [formState, setFormState] = useState(null); // null | { item }
  const [notice, setNotice] = useState('');

  const load = useCallback(async () => {
    setStatus('loading');
    try {
      setItems(await listItems());
      setStatus('ready');
    } catch (error) {
      setLoadError(error.message);
      setStatus('error');
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const categories = useMemo(() => {
    const map = new Map();
    items.forEach((item) => map.set(item.category_id, item.category_name));
    return [...map.entries()]
      .map(([id, name]) => ({ id, name }))
      .sort((a, b) => a.name.localeCompare(b.name, 'id'));
  }, [items]);

  const filtered = useMemo(() => {
    const query = search.trim().toLowerCase();
    return items.filter(
      (item) =>
        (category === 'all' || item.category_id === category) &&
        (!query || item.name.toLowerCase().includes(query)),
    );
  }, [items, search, category]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const currentPage = Math.min(page, totalPages);
  const visible = filtered.slice((currentPage - 1) * PAGE_SIZE, currentPage * PAGE_SIZE);

  const onSaved = (saved, wasEdit) => {
    setFormState(null);
    setNotice(wasEdit ? 'Barang berhasil diperbarui.' : 'Barang berhasil ditambahkan.');
    load();
    return saved;
  };

  const changeSearch = (value) => {
    setSearch(value);
    setPage(1);
  };
  const changeCategory = (value) => {
    setCategory(value);
    setPage(1);
  };

  const openCreate = () => {
    setNotice('');
    setFormState({ item: null });
  };
  const openEdit = (item) => {
    setNotice('');
    setFormState({ item });
  };

  return (
    <div className="page">
      <PageHeader
        title="Inventaris Barang"
        mobileTitle="Inventaris"
        subtitle="Kelola persediaan suku cadang Bengkel Bakas Motor."
        mobileSubtitle={`${items.length} barang tercatat`}
        actions={
          <button type="button" className="btn btn-primary desktop-only" onClick={openCreate}>
            + Tambah Barang
          </button>
        }
      />

      {notice && (
        <p className="alert alert-success" role="status">
          {notice}
        </p>
      )}

      <div className="toolbar">
        <label className="search">
          <Icon name="search" size={18} />
          <input
            value={search}
            onChange={(event) => changeSearch(event.target.value)}
            placeholder="Cari nama barang..."
            aria-label="Cari nama barang"
          />
        </label>
        <div className="chips" role="group" aria-label="Filter kategori">
          <button
            type="button"
            className={`chip${category === 'all' ? ' active' : ''}`}
            onClick={() => changeCategory('all')}
          >
            Semua
          </button>
          {categories.map((entry) => (
            <button
              key={entry.id}
              type="button"
              className={`chip${category === entry.id ? ' active' : ''}`}
              onClick={() => changeCategory(entry.id)}
            >
              {entry.name}
            </button>
          ))}
        </div>
      </div>

      {status === 'loading' && <p className="state-box">Memuat data barang…</p>}
      {status === 'error' && (
        <div className="state-box state-error">
          <p>{loadError}</p>
          <button type="button" className="btn btn-secondary" onClick={load}>
            Coba Lagi
          </button>
        </div>
      )}

      {status === 'ready' && (
        <>
          {/* Tabel untuk desktop */}
          <div className="card table-card desktop-only">
            <table className="table">
              <thead>
                <tr>
                  <th>Nama Barang</th>
                  <th>Kategori</th>
                  <th>Stok</th>
                  <th>Min. Stok</th>
                  <th>Satuan</th>
                  <th className="num">Harga Modal</th>
                  <th className="num">Harga Jual</th>
                  <th>Aksi</th>
                </tr>
              </thead>
              <tbody>
                {visible.map((item) => {
                  const low = isLowStock(item);
                  return (
                    <tr key={item.id} className={low ? 'row-low' : ''}>
                      <td className="cell-name">{item.name}</td>
                      <td className="cell-muted">{item.category_name}</td>
                      <td>
                        <span className={low ? 'stock-low' : ''}>{formatNumber(item.stock)}</span>
                        {low && (
                          <span className="inline-badge">
                            <Badge tone="red">Menipis</Badge>
                          </span>
                        )}
                      </td>
                      <td>{formatNumber(item.min_stock)}</td>
                      <td className="cell-muted">{item.unit}</td>
                      <td className="num">{formatRupiah(item.cost_price)}</td>
                      <td className="num">{formatRupiah(item.selling_price)}</td>
                      <td>
                        <button
                          type="button"
                          className="icon-btn"
                          onClick={() => openEdit(item)}
                          aria-label={`Ubah ${item.name}`}
                        >
                          <Icon name="pencil" size={18} />
                        </button>
                      </td>
                    </tr>
                  );
                })}
                {visible.length === 0 && (
                  <tr>
                    <td colSpan={8} className="empty-row">
                      {items.length === 0 ? 'Belum ada barang. Tambahkan barang pertama Anda.' : 'Tidak ada barang yang cocok.'}
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
            <div className="table-footer">
              <span>
                Menampilkan {visible.length} dari {filtered.length} barang
              </span>
              <div className="pager">
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={currentPage <= 1}
                  onClick={() => setPage(currentPage - 1)}
                >
                  Sebelumnya
                </button>
                <button
                  type="button"
                  className="btn btn-soft"
                  disabled={currentPage >= totalPages}
                  onClick={() => setPage(currentPage + 1)}
                >
                  Berikutnya
                </button>
              </div>
            </div>
          </div>

          {/* Kartu untuk mobile (tanpa paginasi, daftar bisa di-scroll) */}
          <ul className="item-cards mobile-only">
            {filtered.map((item) => {
              const low = isLowStock(item);
              return (
                <li key={item.id}>
                  <button
                    type="button"
                    className={`item-card${low ? ' item-card-low' : ''}`}
                    onClick={() => openEdit(item)}
                  >
                    <span className="item-card-top">
                      <strong>{item.name}</strong>
                      {low && <Badge tone="red">Menipis</Badge>}
                    </span>
                    <span className="item-card-category">{item.category_name}</span>
                    <span className="item-card-grid">
                      <span>
                        <small>Stok · min. {formatNumber(item.min_stock)}</small>
                        <b className={low ? 'stock-low' : ''}>
                          {formatNumber(item.stock)} {item.unit}
                        </b>
                      </span>
                      <span>
                        <small>Modal</small>
                        <b>{formatRupiah(item.cost_price)}</b>
                      </span>
                      <span>
                        <small>Jual</small>
                        <b>{formatRupiah(item.selling_price)}</b>
                      </span>
                    </span>
                  </button>
                </li>
              );
            })}
            {filtered.length === 0 && (
              <li className="state-box">
                {items.length === 0 ? 'Belum ada barang. Tambahkan barang pertama Anda.' : 'Tidak ada barang yang cocok.'}
              </li>
            )}
          </ul>

          <button type="button" className="fab mobile-only" onClick={openCreate} aria-label="Tambah barang">
            <Icon name="plus" size={26} />
          </button>
        </>
      )}

      {formState && (
        <ItemFormModal
          item={formState.item}
          categories={categories.map((entry) => entry.name)}
          onClose={() => setFormState(null)}
          onSaved={onSaved}
        />
      )}
    </div>
  );
}
