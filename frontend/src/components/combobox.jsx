import { useEffect, useId, useRef, useState } from 'react';
import Icon from './icons.jsx';

/**
 * Input dengan daftar saran.
 * - options: [{ value, label, hint?, disabled? }]
 * - allowCreate: tampilkan opsi "Buat kategori baru" bila teks belum ada di daftar.
 */
export default function Combobox({
  id,
  value,
  onChange,
  onSelect,
  options,
  placeholder,
  allowCreate = false,
  createLabel = (text) => `Buat baru: "${text}"`,
  invalid = false,
  autoComplete = 'off',
}) {
  const [open, setOpen] = useState(false);
  const rootRef = useRef(null);
  const listId = useId();

  useEffect(() => {
    if (!open) return undefined;
    const onPointerDown = (event) => {
      if (rootRef.current && !rootRef.current.contains(event.target)) setOpen(false);
    };
    document.addEventListener('pointerdown', onPointerDown);
    return () => document.removeEventListener('pointerdown', onPointerDown);
  }, [open]);

  const query = value.trim().toLowerCase();
  const filtered = options.filter((option) => option.label.toLowerCase().includes(query));
  const hasExact = options.some((option) => option.label.toLowerCase() === query);
  const showCreate = allowCreate && query.length > 0 && !hasExact;

  const choose = (option) => {
    if (option.disabled) return;
    onSelect(option);
    setOpen(false);
  };

  const onKeyDown = (event) => {
    if (event.key === 'Escape') {
      setOpen(false);
    } else if (event.key === 'Enter' && open) {
      const first = filtered.find((option) => !option.disabled);
      if (first) {
        event.preventDefault();
        choose(first);
      } else if (showCreate) {
        event.preventDefault();
        setOpen(false);
      }
    }
  };

  return (
    <div className="combobox" ref={rootRef}>
      <input
        id={id}
        className={`input${invalid ? ' input-invalid' : ''}`}
        value={value}
        placeholder={placeholder}
        autoComplete={autoComplete}
        role="combobox"
        aria-expanded={open}
        aria-controls={listId}
        aria-autocomplete="list"
        onFocus={() => setOpen(true)}
        onChange={(event) => {
          onChange(event.target.value);
          setOpen(true);
        }}
        onKeyDown={onKeyDown}
      />
      {open && (filtered.length > 0 || showCreate) && (
        <ul className="combobox-list" id={listId} role="listbox">
          {filtered.map((option) => (
            <li key={option.value} role="option" aria-selected={false} aria-disabled={option.disabled}>
              <button
                type="button"
                className="combobox-option"
                disabled={option.disabled}
                onClick={() => choose(option)}
              >
                <span>{option.label}</span>
                {option.hint && <small>{option.hint}</small>}
              </button>
            </li>
          ))}
          {showCreate && (
            <li role="option" aria-selected={false}>
              <button
                type="button"
                className="combobox-option combobox-create"
                onClick={() => {
                  onSelect({ value: null, label: value.trim(), created: true });
                  setOpen(false);
                }}
              >
                <Icon name="plus" size={16} />
                <span>{createLabel(value.trim())}</span>
              </button>
            </li>
          )}
        </ul>
      )}
      {open && filtered.length === 0 && !showCreate && (
        <div className="combobox-list combobox-empty">Tidak ada hasil</div>
      )}
    </div>
  );
}
