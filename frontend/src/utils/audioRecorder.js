/**
 * Audio Recorder Utility
 * Uses browser MediaRecorder API to record audio from microphone
 */

export class AudioRecorder {
  constructor() {
    this.mediaRecorder = null;
    this.audioChunks = [];
    this.audioBlob = null;
    this.stream = null;
  }

  /**
   * Start recording
   */
  async start() {
    try {
      this.stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      this.mediaRecorder = new MediaRecorder(this.stream);
      this.audioChunks = [];

      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.audioChunks.push(event.data);
        }
      };

      this.mediaRecorder.onstop = () => {
        this.audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' });
      };

      this.mediaRecorder.start();
      return true;
    } catch (error) {
      console.error('Failed to start recording:', error);
      throw new Error('Mikrofon-Zugriff fehlgeschlagen. Bitte erlauben Sie den Zugriff auf das Mikrofon.');
    }
  }

  /**
   * Stop recording
   */
  stop() {
    return new Promise((resolve) => {
      if (this.mediaRecorder && this.mediaRecorder.state !== 'inactive') {
        this.mediaRecorder.onstop = () => {
          this.audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' });

          // Stop all tracks
          if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
          }

          resolve(this.audioBlob);
        };
        this.mediaRecorder.stop();
      } else {
        resolve(null);
      }
    });
  }

  /**
   * Get audio blob
   */
  getAudioBlob() {
    return this.audioBlob;
  }

  /**
   * Get audio URL for playback
   */
  getAudioURL() {
    if (this.audioBlob) {
      return URL.createObjectURL(this.audioBlob);
    }
    return null;
  }

  /**
   * Check if recording is active
   */
  isRecording() {
    return this.mediaRecorder && this.mediaRecorder.state === 'recording';
  }

  /**
   * Get recording duration (approximation)
   */
  getDuration() {
    if (this.audioBlob) {
      // Approximate duration based on blob size
      // This is not accurate, actual duration needs audio decoding
      return Math.floor(this.audioBlob.size / 16000); // rough estimate for webm
    }
    return 0;
  }
}
