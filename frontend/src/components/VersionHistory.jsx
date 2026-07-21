import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './VersionHistory.css';

const VersionHistory = ({ letterId }) => {
  const [versions, setVersions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [expandedVersion, setExpandedVersion] = useState(null);

  useEffect(() => {
    loadVersions();
  }, [letterId]);

  const loadVersions = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`/api/letters/${letterId}/versions`, {
        headers: {
          'Authorization': 'Basic ' + btoa('demo:demo123')
        }
      });
      setVersions(response.data);
      setError(null);
    } catch (err) {
      setError('Fehler beim Laden der Versionshistorie');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString('de-DE', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getActionIcon = (action) => {
    switch (action) {
      case 'created':
        return '📝';
      case 'transcribed':
      case 'transcription':
        return '🎤';
      case 'ai_enhanced':
      case 'ai_enhancement':
        return '🤖';
      case 'edited':
      case 'user_edit':
        return '✏️';
      case 'approved':
      case 'approval':
        return '✅';
      case 'sent':
        return '📧';
      default:
        return '📄';
    }
  };

  const getActionLabel = (action) => {
    switch (action) {
      case 'created':
        return 'Erstellt';
      case 'transcribed':
      case 'transcription':
        return 'Diktiert';
      case 'ai_enhanced':
      case 'ai_enhancement':
        return 'KI-Optimierung';
      case 'edited':
      case 'user_edit':
        return 'Bearbeitet';
      case 'approved':
      case 'approval':
        return 'Freigegeben';
      case 'sent':
        return 'Versendet';
      default:
        return action;
    }
  };

  const toggleExpand = (versionId) => {
    setExpandedVersion(expandedVersion === versionId ? null : versionId);
  };

  if (loading) {
    return <div className="version-history-loading">Lade Versionshistorie...</div>;
  }

  if (error) {
    return <div className="version-history-error">{error}</div>;
  }

  if (versions.length === 0) {
    return <div className="version-history-empty">Keine Versionshistorie vorhanden</div>;
  }

  return (
    <div className="version-history">
      <h3>Versionshistorie</h3>
      <div className="version-timeline">
        {versions.map((version, index) => (
          <div key={version.id} className="version-entry">
            <div className="version-marker">
              <span className="version-icon">{getActionIcon(version.action)}</span>
              {index < versions.length - 1 && <div className="version-line"></div>}
            </div>
            <div className="version-content">
              <div className="version-header" onClick={() => toggleExpand(version.id)}>
                <div className="version-meta">
                  <span className="version-action">{getActionLabel(version.action)}</span>
                  {version.section && <span className="version-section"> ({version.section})</span>}
                  <span className="version-date">{formatDate(version.created_at)}</span>
                </div>
                <button className="version-toggle">
                  {expandedVersion === version.id ? '▼' : '▶'}
                </button>
              </div>
              {expandedVersion === version.id && (
                <div className="version-details">
                  <div className="version-text">
                    <h4>Briefinhalt:</h4>
                    <div className="section-content">
                      <strong>Diagnose:</strong>
                      <p>{version.diagnosis || '—'}</p>
                    </div>
                    <div className="section-content">
                      <strong>Anamnese:</strong>
                      <p>{version.anamnesis || '—'}</p>
                    </div>
                    <div className="section-content">
                      <strong>Befunde:</strong>
                      <p>{version.findings || '—'}</p>
                    </div>
                    <div className="section-content">
                      <strong>Therapie:</strong>
                      <p>{version.therapy || '—'}</p>
                    </div>
                    <div className="section-content">
                      <strong>Procedere:</strong>
                      <p>{version.procedere || '—'}</p>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default VersionHistory;
