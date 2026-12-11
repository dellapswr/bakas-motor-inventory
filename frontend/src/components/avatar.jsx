import { getInitials } from '../utils/format.js';

export default function Avatar({ name, className = '' }) {
  return (
    <span className={`avatar ${className}`} aria-label={name}>
      {getInitials(name)}
    </span>
  );
}
