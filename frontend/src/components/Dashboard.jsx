import { useState, useEffect } from 'react';
import { letterService } from '../services/letterService';
import { patientService } from '../services/patientService';
import { authService } from '../services/authService';
import LetterEditor from './LetterEditor';
import './Dashboard.css';

function Dashboard({ user, onLogout }) {
  const [letters, setLetters] = useState([]);
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('all'); // all, draft, approved, sent
  const [editingLetterId, setEditingLetterId] = useState(null);

  useEffect(() => {
    loadData();
  }, [filter]);

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const statusFilter = filter === 'all' ? null : filter;
      const [lettersData, patientsData] = await Promise.all([
        letterService.list(null, statusFilter),
        patientService.list(),
      ]);
      setLetters(lettersData);
      setPatients(patientsData);
    } catch (err) {
      setError('Fehler beim Laden der Daten: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    try {
      await authService.logout();
      onLogout();
    } catch (err) {
      console.error('Logout error:', err);
      onLogout(); // Logout anyway on client side
    }
  };

  const getPatientName = (patientId) => {
    const patient = patients.find(p => p.id === patientId);
    return patient ? `${patient.first_name} ${patient.last_name}` : 'Unbekannt';
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('de-DE');
  };

  const getStatusBadge = (status) => {
    const badges = {
      draft: { label: 'Entwurf', className: 'status-draft' },
      approved: { label: 'Genehmigt', className: 'status-approved' },
      sent: { label: 'Gesendet', className: 'status-sent' },
    };
    const badge = badges[status] || badges.draft;
    return <span className={`status-badge ${badge.className}`}>{badge.label}</span>;
  };

  const handleEditLetter = (letterId) => {
    setEditingLetterId(letterId);
  };

  const handleCloseEditor = () => {
    setEditingLetterId(null);
  };

  const handleSaveEditor = () => {
    loadData(); // Reload data after saving
  };

  // Show letter editor if editing
  if (editingLetterId) {
    return (
      <LetterEditor
        letterId={editingLetterId}
        onClose={handleCloseEditor}
        onSave={handleSaveEditor}
      />
    );
  }

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <div>
          <h1>eArztbrief System</h1>
          <p className="user-info">Angemeldet als: <strong>{user.username}</strong></p>
        </div>
        <button onClick={handleLogout} className="btn-secondary">
          Abmelden
        </button>
      </header>

      <div className="dashboard-content">
        <div className="content-header">
          <h2>Arztbriefe</h2>
          <div className="filter-buttons">
            <button
              className={filter === 'all' ? 'active' : ''}
              onClick={() => setFilter('all')}
            >
              Alle ({letters.length})
            </button>
            <button
              className={filter === 'draft' ? 'active' : ''}
              onClick={() => setFilter('draft')}
            >
              Entwürfe
            </button>
            <button
              className={filter === 'approved' ? 'active' : ''}
              onClick={() => setFilter('approved')}
            >
              Genehmigt
            </button>
            <button
              className={filter === 'sent' ? 'active' : ''}
              onClick={() => setFilter('sent')}
            >
              Gesendet
            </button>
          </div>
        </div>

        {error && <div className="error-message">{error}</div>}

        {loading ? (
          <div className="loading">Lade Arztbriefe...</div>
        ) : letters.length === 0 ? (
          <div className="empty-state">
            <p>Keine Arztbriefe gefunden.</p>
            <p className="hint">Klicken Sie auf "Neuer Arztbrief", um einen neuen Brief zu erstellen.</p>
          </div>
        ) : (
          <div className="letters-list">
            {letters.map((letter) => (
              <div key={letter.id} className="letter-card">
                <div className="letter-header">
                  <div>
                    <h3>{getPatientName(letter.patient_id)}</h3>
                    <p className="letter-date">{formatDate(letter.letter_date)}</p>
                  </div>
                  {getStatusBadge(letter.status)}
                </div>
                <div className="letter-content">
                  {letter.diagnosen && (
                    <p><strong>Diagnosen:</strong> {letter.diagnosen.substring(0, 100)}{letter.diagnosen.length > 100 ? '...' : ''}</p>
                  )}
                  {letter.anamnese && (
                    <p><strong>Anamnese:</strong> {letter.anamnese.substring(0, 100)}{letter.anamnese.length > 100 ? '...' : ''}</p>
                  )}
                </div>
                <div className="letter-actions">
                  <button className="btn-link" onClick={() => handleEditLetter(letter.id)}>
                    Ansehen
                  </button>
                  <button className="btn-link" onClick={() => handleEditLetter(letter.id)}>
                    Bearbeiten
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}

        <div className="stats">
          <div className="stat-card">
            <h3>{letters.length}</h3>
            <p>Gesamt Arztbriefe</p>
          </div>
          <div className="stat-card">
            <h3>{patients.length}</h3>
            <p>Patienten</p>
          </div>
          <div className="stat-card">
            <h3>{letters.filter(l => l.status === 'draft').length}</h3>
            <p>Entwürfe</p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
