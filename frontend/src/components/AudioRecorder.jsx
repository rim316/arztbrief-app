import { useState, useRef, useEffect } from 'react';
import { AudioRecorder as AudioRecorderUtil } from '../utils/audioRecorder';
import './AudioRecorder.css';

function AudioRecorder({ onTranscriptionComplete, sectionName }) {
  const [isRecording, setIsRecording] = useState(false);
  const [audioURL, setAudioURL] = useState(null);
  const [duration, setDuration] = useState(0);
  const [error, setError] = useState('');
  const recorderRef = useRef(null);
  const timerRef = useRef(null);

  useEffect(() => {
    return () => {
      // Cleanup timer on unmount
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
      // Revoke audio URL
      if (audioURL) {
        URL.revokeObjectURL(audioURL);
      }
    };
  }, [audioURL]);

  const startRecording = async () => {
    setError('');
    setAudioURL(null);
    setDuration(0);

    try {
      recorderRef.current = new AudioRecorderUtil();
      await recorderRef.current.start();
      setIsRecording(true);

      // Start duration timer
      const startTime = Date.now();
      timerRef.current = setInterval(() => {
        setDuration(Math.floor((Date.now() - startTime) / 1000));
      }, 1000);
    } catch (err) {
      setError(err.message);
    }
  };

  const stopRecording = async () => {
    if (timerRef.current) {
      clearInterval(timerRef.current);
    }

    const blob = await recorderRef.current.stop();
    setIsRecording(false);

    if (blob) {
      const url = URL.createObjectURL(blob);
      setAudioURL(url);
    }
  };

  const handleFinalize = () => {
    console.log('[AudioRecorder] handleFinalize called');
    if (recorderRef.current && recorderRef.current.getAudioBlob()) {
      const blob = recorderRef.current.getAudioBlob();
      console.log('[AudioRecorder] Blob size:', blob.size, 'Section:', sectionName);
      onTranscriptionComplete(blob, sectionName);
      // Reset
      setAudioURL(null);
      setDuration(0);
    } else {
      console.error('[AudioRecorder] No audio blob available');
    }
  };

  const handleDiscard = () => {
    if (audioURL) {
      URL.revokeObjectURL(audioURL);
    }
    setAudioURL(null);
    setDuration(0);
    recorderRef.current = null;
  };

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="audio-recorder">
      {error && <div className="recorder-error">{error}</div>}

      {!isRecording && !audioURL && (
        <button onClick={startRecording} className="btn-record">
          🎤 Aufnahme starten
        </button>
      )}

      {isRecording && (
        <div className="recording-controls">
          <div className="recording-indicator">
            <span className="pulse-dot"></span>
            <span>Aufnahme läuft: {formatDuration(duration)}</span>
          </div>
          <button onClick={stopRecording} className="btn-stop">
            ⏹️ Stopp
          </button>
        </div>
      )}

      {audioURL && !isRecording && (
        <div className="playback-controls">
          <div className="playback-info">
            <span>✓ Aufnahme bereit ({formatDuration(duration)})</span>
          </div>
          <audio controls src={audioURL} className="audio-player" />
          <div className="playback-actions">
            <button onClick={handleDiscard} className="btn-secondary-small">
              🗑️ Verwerfen
            </button>
            <button onClick={handleFinalize} className="btn-primary-small">
              ✓ Transkribieren
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default AudioRecorder;
