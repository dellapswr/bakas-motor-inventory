import { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import BikeIllustration from '../components/bike-illustration.jsx';
import Icon from '../components/icons.jsx';
import { useAuth } from '../context/auth-context.jsx';

export default function LoginPage() {
  const { user, login, sessionExpired } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  if (user) return <Navigate to="/inventaris" replace />;

  const onSubmit = async (event) => {
    event.preventDefault();
    if (!username.trim() || !password) {
      setError('Username dan kata sandi wajib diisi.');
      return;
    }
    setSubmitting(true);
    setError('');
    try {
      await login(username.trim(), password);
      navigate('/inventaris', { replace: true });
    } catch (err) {
      setError(err.message);
      setSubmitting(false);
    }
  };

  return (
    <div className="login">
      <div className="login-hero">
        <div className="brand">
          <span className="brand-mark">B</span>
          <span className="brand-name">Bakas Motor</span>
        </div>

        <div className="login-copy">
          <p className="login-eyebrow">Asah 2026 Capstone Project</p>
          <h1 className="login-title">
            Stok Rapi,
            <br />
            Bengkel <em>Melaju.</em>
          </h1>
          <p className="login-desc desktop-only">
            Aplikasi manajemen persediaan berbasis web untuk meningkatkan efisiensi operasional Bengkel Bakas Motor.
          </p>
          <p className="login-desc mobile-only">Kelola stok dan transaksi Bengkel Bakas Motor dengan mudah.</p>
        </div>

        <BikeIllustration className="login-bike" />
        <p className="login-footer">
          Tim A26-CS209 <span aria-hidden="true">|</span> Bakas Motor
        </p>
      </div>

      <div className="login-panel">
        <form className="login-card" onSubmit={onSubmit} noValidate>
          {sessionExpired && (
            <p className="alert alert-warn" role="alert">
              <Icon name="alert" size={16} />
              Sesi Anda telah berakhir. Silakan masuk kembali.
            </p>
          )}
          {error && (
            <p className="alert alert-error" role="alert">
              {error}
            </p>
          )}

          <h2 className="login-card-title">Masuk</h2>
          <p className="login-card-desc">Masuk untuk mengelola stok dan transaksi bengkel Anda.</p>

          <div className="field">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              className="input"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              autoComplete="username"
              autoCapitalize="none"
              spellCheck={false}
              placeholder="Masukkan username"
            />
          </div>
          <div className="field">
            <label htmlFor="password">Kata Sandi</label>
            <input
              id="password"
              type="password"
              className="input"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              autoComplete="current-password"
              placeholder="••••••••"
            />
          </div>

          <button type="submit" className="btn btn-primary btn-block" disabled={submitting}>
            {submitting ? 'Memproses…' : 'Masuk'}
          </button>
        </form>
      </div>
    </div>
  );
}
