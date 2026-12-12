// Ilustrasi sepeda motor untuk halaman login (digambar sendiri, gaya garis tebal).
export default function BikeIllustration({ className }) {
  const ink = '#252d3a';
  return (
    <svg
      className={className}
      viewBox="0 0 390 200"
      role="img"
      aria-label="Ilustrasi sepeda motor dengan tas perkakas dan botol oli"
    >
      {/* garis kecepatan */}
      <g stroke="#f08a2c" strokeWidth="5" strokeLinecap="round">
        <path d="M8 62h42" />
        <path d="M20 80h36" />
        <path d="M2 100h30" />
      </g>

      {/* tas perkakas */}
      <g stroke={ink} strokeWidth="4" strokeLinejoin="round" strokeLinecap="round">
        <path d="M18 164v-8a6 6 0 0 1 6-6h28a6 6 0 0 1 6 6v8" fill="none" />
        <rect x="8" y="160" width="62" height="42" rx="5" fill="#f08a2c" transform="translate(0 -12)" />
        <rect x="31" y="170" width="16" height="12" rx="2" fill="#ffd27a" transform="translate(0 -12)" />
      </g>

      {/* botol oli */}
      <g stroke={ink} strokeWidth="4" strokeLinejoin="round" strokeLinecap="round">
        <rect x="338" y="144" width="28" height="48" rx="8" fill="#f08a2c" />
        <rect x="345" y="132" width="14" height="14" rx="3" fill="#ffd27a" />
        <path d="M352 158c-5 7-6 11-6 14a6 6 0 0 0 12 0c0-3-1-7-6-14z" fill="#ffd27a" strokeWidth="3" />
      </g>

      <g transform="translate(42 0)">
      {/* knalpot & mesin */}
      <g stroke={ink} strokeWidth="4" strokeLinejoin="round" strokeLinecap="round">
        <rect x="96" y="150" width="74" height="12" rx="6" fill="#bfc9d4" />
        <rect x="118" y="118" width="66" height="32" rx="4" fill="#bfc9d4" />
        <path d="M128 128h46M128 138h46" fill="none" />
      </g>

      {/* roda */}
      <g stroke={ink} strokeWidth="6">
        <circle cx="88" cy="150" r="42" fill="#2e86c1" stroke={ink} />
        <circle cx="88" cy="150" r="30" fill="#f4f7fb" strokeWidth="4" />
        <circle cx="248" cy="150" r="42" fill="#2e86c1" stroke={ink} />
        <circle cx="248" cy="150" r="30" fill="#f4f7fb" strokeWidth="4" />
      </g>
      <g stroke={ink} strokeWidth="3" strokeLinecap="round">
        <path d="M88 122v56M60 150h56M68 130l40 40M108 130l-40 40" />
        <path d="M248 122v56M220 150h56M228 130l40 40M268 130l-40 40" />
      </g>
      <circle cx="88" cy="150" r="6" fill="#bfc9d4" stroke={ink} strokeWidth="3" />
      <circle cx="248" cy="150" r="6" fill="#bfc9d4" stroke={ink} strokeWidth="3" />

      {/* rangka & garpu depan */}
      <g stroke={ink} strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" fill="none">
        <path d="M248 150 218 78" />
        <path d="M218 78 206 54" />
        <path d="M88 150l40-34 54-2" />
      </g>

      {/* tangki */}
      <g stroke={ink} strokeWidth="4" strokeLinejoin="round" strokeLinecap="round">
        <path
          d="M118 88c8-22 52-30 92-22l-2 30c-30 6-62 6-92 0z"
          fill="#5aa9e0"
        />
        <path d="M130 98c26 5 52 5 76 0l-2 14c-24 4-48 4-72 0z" fill="#2e86c1" />
        <rect x="148" y="66" width="22" height="9" rx="3" fill="#bfc9d4" />
      </g>

      {/* jok */}
      <g stroke={ink} strokeWidth="4" strokeLinejoin="round" strokeLinecap="round">
        <path d="M70 90c0-8 8-12 20-12h42c4 0 6 3 6 6s-3 6-8 6H88c-9 0-18 0-18 0z" fill={ink} />
        <path d="M60 88h14" fill="none" />
      </g>

      {/* setang, spion, lampu */}
      <g stroke={ink} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round">
        <path d="M196 54h28" fill="none" />
        <path d="M200 54c-6-12-8-20-8-28" fill="none" strokeWidth="4" />
        <ellipse cx="192" cy="22" rx="10" ry="7" fill="#bfc9d4" strokeWidth="4" />
        <path d="M214 76c0-10 8-16 22-16s20 6 20 16-6 18-20 18-22-8-22-18z" fill="#2e86c1" strokeWidth="4" />
        <ellipse cx="258" cy="76" rx="12" ry="14" fill="#ffd54a" strokeWidth="4" />
      </g>
      </g>
    </svg>
  );
}
