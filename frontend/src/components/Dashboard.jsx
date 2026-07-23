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
  const [activeTab, setActiveTab] = useState('letters'); // letters, patients
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [createForm, setCreateForm] = useState({ patient_id: '', subject: '' });
  const [creating, setCreating] = useState(false);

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

  const handleCreateLetter = async (e) => {
    e.preventDefault();
    if (!createForm.patient_id) return;
    setCreating(true);
    try {
      const newLetter = await letterService.create({
        patient_id: parseInt(createForm.patient_id),
        subject: createForm.subject || '',
      });
      setShowCreateModal(false);
      setCreateForm({ patient_id: '', subject: '' });
      setEditingLetterId(newLetter.id);
    } catch (err) {
      setError('Fehler beim Erstellen des Arztbriefes: ' + (err.response?.data?.detail || err.message));
      setShowCreateModal(false);
    } finally {
      setCreating(false);
    }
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
          <div className="tab-buttons">
            <button
              className={activeTab === 'letters' ? 'active' : ''}
              onClick={() => setActiveTab('letters')}
            >
              Arztbriefe ({letters.length})
            </button>
            <button
              className={activeTab === 'patients' ? 'active' : ''}
              onClick={() => setActiveTab('patients')}
            >
              Patienten ({patients.length})
            </button>
          </div>
          {activeTab === 'letters' && (
            <div className="header-actions">
              <div className="filter-buttons">
                <button className={filter === 'all' ? 'active' : ''} onClick={() => setFilter('all')}>Alle</button>
                <button className={filter === 'draft' ? 'active' : ''} onClick={() => setFilter('draft')}>Entwürfe</button>
                <button className={filter === 'approved' ? 'active' : ''} onClick={() => setFilter('approved')}>Genehmigt</button>
                <button className={filter === 'sent' ? 'active' : ''} onClick={() => setFilter('sent')}>Gesendet</button>
              </div>
              <button className="btn-primary" onClick={() => setShowCreateModal(true)}>
                + Neuer Arztbrief
              </button>
            </div>
          )}
        </div>

        {error && <div className="error-message">{error}</div>}

        {loading ? (
          <div className="loading">Lade Daten...</div>
        ) : activeTab === 'letters' ? (
          <>
            {letters.length === 0 ? (
              <div className="empty-state">
                <p>Keine Arztbriefe gefunden.</p>
                <p className="hint">Klicken Sie auf "+ Neuer Arztbrief", um einen neuen Brief zu erstellen.</p>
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
                      <button className="btn-link" onClick={() => handleEditLetter(letter.id)}>Ansehen</button>
                      <button className="btn-link" onClick={() => handleEditLetter(letter.id)}>Bearbeiten</button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </>
        ) : (
          /* Patients tab */
          <div className="patients-list">
            {patients.length === 0 ? (
              <div className="empty-state">
                <p>Keine Patienten gefunden.</p>
              </div>
            ) : (
              patients.map((p) => (
                <div key={p.id} className="patient-card">
                  <div className="patient-info">
                    <h3>{p.first_name} {p.last_name}</h3>
                    <p className="patient-meta">
                      <span>ID: {p.patient_id}</span>
                      <span>geb. {formatDate(p.date_of_birth)}</span>
                      <span>{p.gender}</span>
                    </p>
                    <p className="patient-insurance">{p.insurance_name} · {p.insurance_number}</p>
                  </div>
                  <button
                    className="btn-primary btn-sm"
                    onClick={() => {
                      setCreateForm({ patient_id: String(p.id), subject: '' });
                      setShowCreateModal(true);
                      setActiveTab('letters');
                    }}
                  >
                    Arztbrief erstellen
                  </button>
                </div>
              ))
            )}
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

      {/* Create Letter Modal */}
      {showCreateModal && (
        <div className="modal-overlay" onClick={() => setShowCreateModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h2>Neuer Arztbrief</h2>
            <form onSubmit={handleCreateLetter}>
              <div className="form-group">
                <label>Patient *</label>
                <select
                  value={createForm.patient_id}
                  onChange={(e) => setCreateForm(prev => ({ ...prev, patient_id: e.target.value }))}
                  required
                >
                  <option value="">Patient auswählen...</option>
                  {patients.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.last_name}, {p.first_name} ({p.patient_id})
                    </option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Betreff (optional)</label>
                <input
                  type="text"
                  value={createForm.subject}
                  onChange={(e) => setCreateForm(prev => ({ ...prev, subject: e.target.value }))}
                  placeholder="z.B. Kardiologischer Befundbericht"
                />
              </div>
              <div className="modal-actions">
                <button type="button" className="btn-secondary-dark" onClick={() => setShowCreateModal(false)}>
                  Abbrechen
                </button>
                <button type="submit" className="btn-primary" disabled={creating || !createForm.patient_id}>
                  {creating ? 'Erstelle...' : 'Erstellen'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;
