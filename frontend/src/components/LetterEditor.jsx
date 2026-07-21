import { useState, useEffect } from 'react';
import { letterService } from '../services/letterService';
import { patientService } from '../services/patientService';
import { recipientService } from '../services/recipientService';
import { aiService } from '../services/aiService';
import { transcriptionService } from '../services/transcriptionService';
import { attachmentService } from '../services/attachmentService';
import AudioRecorder from './AudioRecorder';
import VersionHistory from './VersionHistory';
import './LetterEditor.css';

function LetterEditor({ letterId, onClose, onSave }) {
  const [letter, setLetter] = useState(null);
  const [patient, setPatient] = useState(null);
  const [recipient, setRecipient] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [aiLoading, setAiLoading] = useState({});
  const [warnings, setWarnings] = useState([]);
  const [showRecorder, setShowRecorder] = useState({});
  const [attachments, setAttachments] = useState([]);
  const [uploading, setUploading] = useState(false);

  // Section definitions
  const sections = [
    { key: 'anamnese', label: 'Anamnese', placeholder: 'Vorgeschichte und Beschwerden...' },
    { key: 'diagnosen', label: 'Diagnosen', placeholder: 'Diagnosen...' },
    { key: 'befunde', label: 'Befunde', placeholder: 'Untersuchungsbefunde...' },
    { key: 'untersuchungen', label: 'Untersuchungen', placeholder: 'Durchgeführte Untersuchungen...' },
    { key: 'medikation', label: 'Medikation', placeholder: 'Aktuelle Medikation...' },
    { key: 'therapie', label: 'Therapie', placeholder: 'Durchgeführte Therapie...' },
    { key: 'beurteilung', label: 'Beurteilung', placeholder: 'Ärztliche Beurteilung...' },
    { key: 'empfehlungen', label: 'Empfehlungen', placeholder: 'Empfehlungen...' },
    { key: 'weiterbehandlung', label: 'Weiterbehandlung', placeholder: 'Weitere Maßnahmen...' },
  ];

  useEffect(() => {
    loadLetter();
  }, [letterId]);

  const loadLetter = async () => {
    setLoading(true);
    setError('');
    try {
      const letterData = await letterService.get(letterId);
      setLetter(letterData);

      // Load patient and recipient data
      const [patientData, recipientData, attachmentsData] = await Promise.all([
        patientService.get(letterData.patient_id),
        letterData.recipient_id ? recipientService.get(letterData.recipient_id) : null,
        attachmentService.listForLetter(letterId)
      ]);
      setPatient(patientData);
      setRecipient(recipientData);
      setAttachments(attachmentsData);
    } catch (err) {
      setError('Fehler beim Laden des Arztbriefes: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleSectionChange = (sectionKey, value) => {
    setLetter(prev => ({
      ...prev,
      [sectionKey]: value,
    }));
  };

  const handleEnhanceSection = async (sectionKey) => {
    const rawText = letter[sectionKey];
    if (!rawText || rawText.trim().length === 0) {
      alert('Bitte geben Sie zuerst Text ein.');
      return;
    }

    setAiLoading(prev => ({ ...prev, [sectionKey]: true }));
    try {
      const result = await aiService.enhanceText(sectionKey, rawText);
      handleSectionChange(sectionKey, result.enhanced_text);
    } catch (err) {
      alert('KI-Verbesserung fehlgeschlagen: ' + (err.response?.data?.detail || err.message));
    } finally {
      setAiLoading(prev => ({ ...prev, [sectionKey]: false }));
    }
  };

  const handleGenerateSubject = async () => {
    if (!letter.diagnosen || !patient) {
      alert('Bitte geben Sie zuerst Diagnosen ein.');
      return;
    }

    setAiLoading(prev => ({ ...prev, subject: true }));
    try {
      const result = await aiService.generateSubject(
        letter.diagnosen,
        `${patient.first_name} ${patient.last_name}`
      );
      setLetter(prev => ({ ...prev, betreff: result.subject }));
    } catch (err) {
      alert('Betreffzeile-Generierung fehlgeschlagen: ' + (err.response?.data?.detail || err.message));
    } finally {
      setAiLoading(prev => ({ ...prev, subject: false }));
    }
  };

  const handleCheckCompleteness = async () => {
    setAiLoading(prev => ({ ...prev, completeness: true }));
    try {
      const result = await aiService.checkCompleteness(letterId);
      setWarnings(result.warnings || []);
      if (result.warnings.length === 0) {
        alert('Alle wichtigen Abschnitte sind vorhanden.');
      }
    } catch (err) {
      alert('Vollständigkeitsprüfung fehlgeschlagen: ' + (err.response?.data?.detail || err.message));
    } finally {
      setAiLoading(prev => ({ ...prev, completeness: false }));
    }
  };

  const handleSave = async () => {
    setSaving(true);
    setError('');
    try {
      const updateData = {};
      sections.forEach(section => {
        if (letter[section.key] !== undefined) {
          updateData[section.key] = letter[section.key];
        }
      });
      if (letter.betreff !== undefined) {
        updateData.betreff = letter.betreff;
      }

      await letterService.update(letterId, updateData);
      if (onSave) onSave();
      alert('Arztbrief gespeichert!');
    } catch (err) {
      setError('Fehler beim Speichern: ' + (err.response?.data?.detail || err.message));
    } finally {
      setSaving(false);
    }
  };

  const handleApprove = async () => {
    if (!confirm('Möchten Sie diesen Arztbrief wirklich genehmigen?')) return;

    setSaving(true);
    try {
      await letterService.approve(letterId);
      if (onSave) onSave();
      alert('Arztbrief genehmigt!');
      if (onClose) onClose();
    } catch (err) {
      setError('Fehler beim Genehmigen: ' + (err.response?.data?.detail || err.message));
    } finally {
      setSaving(false);
    }
  };

  const handleSend = async () => {
    if (!recipient?.email) {
      alert('Der Empfänger hat keine E-Mail-Adresse hinterlegt.');
      return;
    }

    if (!confirm(`Möchten Sie diesen Arztbrief wirklich an ${recipient.email} senden?`)) return;

    setSaving(true);
    try {
      await letterService.send(letterId);
      if (onSave) onSave();
      alert('Arztbrief gesendet!');
      if (onClose) onClose();
    } catch (err) {
      setError('Fehler beim Senden: ' + (err.response?.data?.detail || err.message));
    } finally {
      setSaving(false);
    }
  };

  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    setUploading(true);
    try {
      const newAttachment = await attachmentService.upload(letterId, file);
      setAttachments(prev => [...prev, newAttachment]);
    } catch (err) {
      alert('Dateiupload fehlgeschlagen: ' + (err.response?.data?.detail || err.message));
    } finally {
      setUploading(false);
      // Reset input
      event.target.value = '';
    }
  };

  const handleDeleteAttachment = async (attachmentId) => {
    if (!confirm('Möchten Sie diese Datei wirklich löschen?')) return;

    try {
      await attachmentService.delete(attachmentId);
      setAttachments(prev => prev.filter(a => a.id !== attachmentId));
    } catch (err) {
      alert('Fehler beim Löschen: ' + (err.response?.data?.detail || err.message));
    }
  };

  const toggleRecorder = (sectionKey) => {
    setShowRecorder(prev => ({
      ...prev,
      [sectionKey]: !prev[sectionKey]
    }));
  };

  const handleTranscription = async (audioBlob, sectionKey) => {
    console.log('[LetterEditor] handleTranscription called', { letterId, sectionKey, blobSize: audioBlob?.size });
    setAiLoading(prev => ({ ...prev, [sectionKey]: true }));
    try {
      const result = await transcriptionService.transcribe(letterId, audioBlob, sectionKey);
      console.log('[LetterEditor] Transcription result:', result);
      handleSectionChange(sectionKey, result.text);
      setShowRecorder(prev => ({ ...prev, [sectionKey]: false }));
    } catch (err) {
      console.error('[LetterEditor] Transcription error:', err);
      alert('Transkription fehlgeschlagen: ' + (err.response?.data?.detail || err.message));
    } finally {
      setAiLoading(prev => ({ ...prev, [sectionKey]: false }));
    }
  };

  const handleDownloadPDF = () => {
    const url = `/api/documents/letters/${letterId}/pdf`;
    window.open(url, '_blank');
  };

  const handleDownloadDOCX = () => {
    const url = `/api/documents/letters/${letterId}/docx`;
    window.open(url, '_blank');
  };

  if (loading) {
    return <div className="letter-editor loading">Lade Arztbrief...</div>;
  }

  if (error) {
    return (
      <div className="letter-editor error">
        <p>{error}</p>
        <button onClick={onClose}>Schließen</button>
      </div>
    );
  }

  return (
    <div className="letter-editor">
      <div className="editor-header">
        <div>
          <h2>Arztbrief bearbeiten</h2>
          {patient && (
            <p className="patient-info">
              Patient: <strong>{patient.first_name} {patient.last_name}</strong> ({patient.patient_id})
              {recipient && <> • Empfänger: <strong>{recipient.institution_name || `${recipient.first_name} ${recipient.last_name}`}</strong></>}
            </p>
          )}
        </div>
        <button onClick={onClose} className="btn-close">✕</button>
      </div>

      {error && <div className="error-message">{error}</div>}

      {warnings.length > 0 && (
        <div className="warnings-box">
          <h4>⚠️ Hinweise zur Vollständigkeit:</h4>
          <ul>
            {warnings.map((warning, idx) => (
              <li key={idx}>{warning.message}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="editor-actions">
        <button
          onClick={handleGenerateSubject}
          disabled={aiLoading.subject}
          className="btn-ai"
        >
          {aiLoading.subject ? 'Generiere...' : '✨ Betreff generieren'}
        </button>
        <button
          onClick={handleCheckCompleteness}
          disabled={aiLoading.completeness}
          className="btn-secondary"
        >
          {aiLoading.completeness ? 'Prüfe...' : '🔍 Vollständigkeit prüfen'}
        </button>
        <button
          onClick={handleDownloadPDF}
          className="btn-download"
        >
          📄 PDF herunterladen
        </button>
        <button
          onClick={handleDownloadDOCX}
          className="btn-download"
        >
          📝 DOCX herunterladen
        </button>
      </div>

      {/* Subject Line */}
      <div className="section">
        <label>Betreff</label>
        <input
          type="text"
          value={letter.betreff || ''}
          onChange={(e) => handleSectionChange('betreff', e.target.value)}
          placeholder="Betreffzeile des Arztbriefes..."
        />
      </div>

      {/* Sections */}
      {sections.map(section => (
        <div key={section.key} className="section">
          <div className="section-header">
            <label>{section.label}</label>
            <div className="section-buttons">
              <button
                onClick={() => toggleRecorder(section.key)}
                className="btn-dictate"
              >
                {showRecorder[section.key] ? '⏹️ Diktat abbrechen' : '🎤 Diktieren'}
              </button>
              <button
                onClick={() => handleEnhanceSection(section.key)}
                disabled={aiLoading[section.key]}
                className="btn-ai-small"
              >
                {aiLoading[section.key] ? '⏳' : '✨ KI verbessern'}
              </button>
            </div>
          </div>

          {showRecorder[section.key] && (
            <AudioRecorder
              onTranscriptionComplete={(blob) => handleTranscription(blob, section.key)}
              sectionName={section.key}
            />
          )}

          <textarea
            value={letter[section.key] || ''}
            onChange={(e) => handleSectionChange(section.key, e.target.value)}
            placeholder={section.placeholder}
            rows={6}
          />
        </div>
      ))}

      {/* Attachments Section */}
      <div className="section attachments-section">
        <div className="section-header">
          <label>Anlagen</label>
        </div>

        <div className="attachments-list">
          {attachments.length === 0 ? (
            <p className="no-attachments">Keine Anlagen vorhanden.</p>
          ) : (
            <ul>
              {attachments.map(attachment => (
                <li key={attachment.id} className="attachment-item">
                  <span className="attachment-name">📄 {attachment.filename}</span>
                  <div className="attachment-actions">
                    <a
                      href={attachmentService.getDownloadUrl(attachment.id)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="btn-link"
                    >
                      Herunterladen
                    </a>
                    <button
                      onClick={() => handleDeleteAttachment(attachment.id)}
                      className="btn-link btn-link-danger"
                    >
                      Löschen
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="upload-controls">
          <input
            type="file"
            id="file-upload"
            onChange={handleFileUpload}
            style={{ display: 'none' }}
            disabled={uploading}
          />
          <label htmlFor="file-upload" className="btn-secondary">
            {uploading ? 'Lädt hoch...' : '📎 Datei hochladen'}
          </label>
        </div>
      </div>

      <VersionHistory letterId={letterId} />

      <div className="editor-footer">
        <div className="footer-actions">
          <button onClick={onClose} className="btn-secondary">
            Schließen
          </button>
          <button
            onClick={handleSave}
            disabled={saving}
            className="btn-primary"
          >
            {saving ? 'Speichere...' : 'Speichern'}
          </button>
          {letter.status === 'draft' && (
            <button
              onClick={handleApprove}
              disabled={saving}
              className="btn-success"
            >
              ✓ Genehmigen
            </button>
          )}
          {letter.status === 'approved' && (
            <button
              onClick={handleSend}
              disabled={saving || !recipient?.email}
              className="btn-send"
              title={!recipient?.email ? 'Empfänger hat keine E-Mail-Adresse' : ''}
            >
              📧 Senden
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

export default LetterEditor;
