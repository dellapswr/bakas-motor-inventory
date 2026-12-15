function getEmbedUrl(value) {
  if (!value) return null;

  try {
    const url = new URL(value);
    if (url.protocol !== 'http:' && url.protocol !== 'https:') return null;
    url.searchParams.set('embed', 'true');
    return url.toString();
  } catch {
    return null;
  }
}

const streamlitUrl = import.meta.env.VITE_STREAMLIT_URL?.trim() ?? '';
const embedUrl = getEmbedUrl(streamlitUrl);

export default function DashboardPage() {
  if (!embedUrl) {
    return (
      <section className="page dashboard-page">
        <header className="page-header">
          <div className="page-header-text">
            <h1 className="page-title">Dashboard</h1>
            <p className="page-subtitle">
              {streamlitUrl
                ? 'URL Streamlit tidak valid. Gunakan alamat yang diawali http:// atau https://.'
                : 'Tautan dashboard Streamlit belum dikonfigurasi. Isi VITE_STREAMLIT_URL di frontend/.env lalu jalankan ulang frontend.'}
            </p>
          </div>
        </header>
        <div className="state-box" role="status">
          Tampilan dashboard akan muncul di sini setelah alamat Streamlit dikonfigurasi.
        </div>
      </section>
    );
  }

  return (
    <section className="page dashboard-page" aria-label="Dashboard">
      <iframe
        className="dashboard-frame"
        src={embedUrl}
        title="Dashboard Streamlit Bakas Motor"
        allowFullScreen
      />
    </section>
  );
}
