import { useMemo, useState } from 'react';
import { createItem, updateItem } from '../api/items.js';
import Combobox from './combobox.jsx';
import Modal from './modal.jsx';
import NumberInput from './number-input.jsx';

function toForm(item) {
  return {
    name: item?.name ?? '',
    category: item?.category_name ?? '',
    unit: item?.unit ?? '',
    stock: item ? String(item.stock) : '',
    costPrice: item ? String(Math.round(Number(item.cost_price))) : '',
    sellingPrice: item ? String(Math.round(Number(item.selling_price))) : '',
    minStock: item ? String(item.min_stock) : '',
  };
}

export default function ItemFormModal({ item = null, categories, onClose, onSaved }) {
  const isEdit = item !== null;
  const [form, setForm] = useState(() => toForm(item));
  const [errors, setErrors] = useState({});
  const [submitError, setSubmitError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const categoryOptions = useMemo(
    () => categories.map((name) => ({ value: name, label: name })),
    [categories],
  );

  const set = (field) => (value) => {
    setForm((current) => ({ ...current, [field]: value }));
    setErrors((current) => ({ ...current, [field]: undefined }));
  };

  const validate = () => {
    const next = {};
    if (!form.name.trim()) next.name = 'Nama barang wajib diisi.';
    else if (form.name.trim().length > 150) next.name = 'Maksimal 150 karakter.';
    if (!form.category.trim()) next.category = 'Kategori wajib diisi.';
    else if (form.category.trim().length > 100) next.category = 'Maksimal 100 karakter.';
    if (form.unit.trim().length > 20) next.unit = 'Maksimal 20 karakter.';
    return next;
  };

  const onSubmit = async (event) => {
    event.preventDefault();
    const found = validate();
    setErrors(found);
    if (Object.keys(found).length > 0) return;

    const body = {
      name: form.name.trim(),
      category_name: form.category.trim(),
      unit: form.unit.trim() || 'Pcs',
      stock: Number(form.stock || 0),
      min_stock: Number(form.minStock || 0),
      cost_price: Number(form.costPrice || 0),
      selling_price: Number(form.sellingPrice || 0),
    };

    setSubmitting(true);
    setSubmitError('');
    try {
      const saved = isEdit ? await updateItem(item.id, body) : await createItem(body);
      onSaved(saved, isEdit);
    } catch (error) {
      setSubmitError(error.message);
      setSubmitting(false);
    }
  };

  return (
    <Modal
      title={isEdit ? 'Ubah Barang' : 'Tambah Barang'}
      subtitle={isEdit ? 'Perbarui data suku cadang.' : 'Isi data suku cadang yang baru masuk ke bengkel.'}
      onClose={onClose}
      footer={
        <>
          <button type="button" className="btn btn-secondary" onClick={onClose} disabled={submitting}>
            Batal
          </button>
          <button type="submit" form="item-form" className="btn btn-primary" disabled={submitting}>
            {submitting ? 'Menyimpan…' : 'Simpan Barang'}
          </button>
        </>
      }
    >
      <form id="item-form" className="form-grid" onSubmit={onSubmit} noValidate>
        {submitError && (
          <p className="alert alert-error" role="alert">
            {submitError}
          </p>
        )}

        <div className="field field-full">
          <label htmlFor="item-name">Nama Barang</label>
          <input
            id="item-name"
            className={`input${errors.name ? ' input-invalid' : ''}`}
            value={form.name}
            placeholder="Contoh: Oli Mesin MPX2 0.8L (Honda)"
            onChange={(event) => set('name')(event.target.value)}
            autoFocus
          />
          {errors.name && <span className="field-error">{errors.name}</span>}
        </div>

        <div className="field field-full">
          <label htmlFor="item-category">Kategori</label>
          <Combobox
            id="item-category"
            value={form.category}
            onChange={set('category')}
            onSelect={(option) => set('category')(option.label)}
            options={categoryOptions}
            placeholder="Pilih atau ketik kategori"
            allowCreate
            createLabel={(text) => `Buat kategori baru: "${text}"`}
            invalid={Boolean(errors.category)}
          />
          {errors.category ? (
            <span className="field-error">{errors.category}</span>
          ) : (
            <span className="field-hint">Pilih kategori yang ada atau ketik nama baru — kategori dibuat otomatis.</span>
          )}
        </div>

        <div className="field">
          <label htmlFor="item-stock">{isEdit ? 'Stok' : 'Stok Awal'}</label>
          <NumberInput id="item-stock" value={form.stock} onChange={set('stock')} placeholder="0" />
        </div>
        <div className="field">
          <label htmlFor="item-unit">Satuan</label>
          <input
            id="item-unit"
            className={`input${errors.unit ? ' input-invalid' : ''}`}
            value={form.unit}
            placeholder="Botol, Pcs, Set..."
            onChange={(event) => set('unit')(event.target.value)}
          />
          {errors.unit && <span className="field-error">{errors.unit}</span>}
        </div>

        <div className="field">
          <label htmlFor="item-cost">Harga Modal (Rp)</label>
          <NumberInput id="item-cost" value={form.costPrice} onChange={set('costPrice')} placeholder="0" />
        </div>
        <div className="field">
          <label htmlFor="item-price">Harga Jual (Rp)</label>
          <NumberInput id="item-price" value={form.sellingPrice} onChange={set('sellingPrice')} placeholder="0" />
        </div>

        <div className="field field-full">
          <label htmlFor="item-min">Stok Minimum</label>
          <NumberInput id="item-min" value={form.minStock} onChange={set('minStock')} placeholder="5" />
        </div>
      </form>
    </Modal>
  );
}
