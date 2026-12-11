import { useEffect, useRef, useState } from 'react';
import { sendChatMessage } from '../api/ai.js';
import Icon from './icons.jsx';

function RobotMark() {
  return (
    <svg width="40" height="40" viewBox="0 0 40 40" aria-hidden="true">
      <circle cx="20" cy="20" r="20" fill="#fff" />
      <path d="M20 5v5" stroke="#252d3a" strokeWidth="2" strokeLinecap="round" />
      <circle cx="20" cy="5" r="2" fill="#ff7a45" />
      <rect x="9" y="10" width="22" height="19" rx="5" fill="#5aa9e0" stroke="#252d3a" strokeWidth="2" />
      <circle cx="15.5" cy="18" r="2.2" fill="#252d3a" />
      <circle cx="24.5" cy="18" r="2.2" fill="#252d3a" />
      <path d="M16 23.5c2.5 2 5.5 2 8 0" stroke="#252d3a" strokeWidth="2" fill="none" strokeLinecap="round" />
      <rect x="14" y="30" width="12" height="5" rx="2" fill="#252d3a" />
    </svg>
  );
}

const ERROR_REPLY = {
  429: 'Kuota layanan AI sedang habis. Silakan coba lagi beberapa saat lagi.',
  503: 'Asisten sedang tidak tersedia. Silakan coba lagi nanti.',
  504: 'Asisten terlalu lama menjawab. Silakan coba lagi.',
};

export default function Chatbot() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState('');
  const [sending, setSending] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: 'end' });
  }, [messages, sending, open]);

  const send = async (event) => {
    event.preventDefault();
    const text = draft.trim();
    if (!text || sending) return;

    setMessages((current) => [...current, { role: 'user', text }]);
    setDraft('');
    setSending(true);
    try {
      const data = await sendChatMessage(text);
      setMessages((current) => [...current, { role: 'bot', text: data.reply }]);
    } catch (error) {
      const reply = ERROR_REPLY[error.status] ?? 'Maaf, pesan belum terkirim. Silakan coba lagi.';
      setMessages((current) => [...current, { role: 'bot', text: reply, error: true }]);
    } finally {
      setSending(false);
    }
  };

  return (
    <>
      {!open && (
        <button type="button" className="chat-fab" onClick={() => setOpen(true)} aria-label="Buka asisten stok">
          <Icon name="chat" size={24} />
        </button>
      )}

      {open && (
        <section className="chat-panel" aria-label="Asisten Stok">
          <header className="chat-head">
            <RobotMark />
            <div className="chat-head-text">
              <strong>Asisten Stok</strong>
              <small>Tanya seputar stok Bakas Motor</small>
            </div>
            <button type="button" className="chat-close" onClick={() => setOpen(false)} aria-label="Tutup asisten">
              <Icon name="close" size={20} />
            </button>
          </header>

          <div className="chat-body" aria-live="polite">
            {messages.length === 0 && (
              <p className="chat-empty">Tanyakan stok, batas minimum, atau saran restock barang di bengkel.</p>
            )}
            {messages.map((message, index) => (
              <div key={index} className={`chat-bubble chat-${message.role}${message.error ? ' chat-error' : ''}`}>
                {message.text}
              </div>
            ))}
            {sending && <div className="chat-bubble chat-bot chat-typing">Sedang mengetik…</div>}
            <div ref={endRef} />
          </div>

          <form className="chat-input" onSubmit={send}>
            <input
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              placeholder="Tulis pertanyaan..."
              maxLength={500}
              aria-label="Pertanyaan"
            />
            <button type="submit" className="chat-send" disabled={sending || !draft.trim()} aria-label="Kirim">
              <Icon name="send" size={18} />
            </button>
          </form>
        </section>
      )}
    </>
  );
}
