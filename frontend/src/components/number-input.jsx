import { formatNumber } from '../utils/format.js';

/**
 * Input angka bulat dengan pemisah ribuan (40.000).
 * value: string berisi digit saja ('' bila kosong). onChange menerima string digit.
 */
export default function NumberInput({ id, value, onChange, placeholder, invalid = false, ...rest }) {
  const display = value === '' ? '' : formatNumber(value);
  return (
    <input
      id={id}
      className={`input${invalid ? ' input-invalid' : ''}`}
      inputMode="numeric"
      autoComplete="off"
      value={display}
      placeholder={placeholder}
      onChange={(event) => onChange(event.target.value.replace(/\D/g, '').replace(/^0+(?=\d)/, ''))}
      {...rest}
    />
  );
}
