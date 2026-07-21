import { useState } from 'react';
import { authService } from '../services/authService';
import './Login.css';

function Login({ onLoginSuccess }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const user = await authService.login(username, password);
      onLoginSuccess(user);
    } catch (err) {
      setError(err.response?.data?.detail || 'Anmeldung fehlgeschlagen. Bitte überprüfen Sie Ihre Anmeldedaten.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <h1>eArztbrief System</h1>
        <p className="subtitle">AI-gestütztes Arzbriefsystem</p>

        <form onSubmit={handleSubmit} className="login-form">
          <div className="form-group">
            <label htmlFor="username">Benutzername</label>
            <input
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="dr.kardio"
              required
              autoFocus
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Passwort</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Passwort"
              required
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" disabled={loading} className="btn-primary">
            {loading ? 'Anmelden...' : 'Anmelden'}
          </button>
        </form>

        <div className="demo-info">
          <p><strong>Demo-Zugang:</strong></p>
          <p>Benutzername: <code>dr.kardio</code></p>
          <p>Passwort: <code>demo123</code></p>
        </div>
      </div>
    </div>
  );
}

export default Login;
