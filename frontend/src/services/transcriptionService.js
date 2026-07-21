/**
 * Transcription Service
 */

import api from './api';

export const transcriptionService = {
  /**
   * Transcribe audio file
   */
  async transcribe(letterId, audioBlob, sectionName) {
    const formData = new FormData();
    formData.append('letter_id', letterId);
    formData.append('audio', audioBlob, 'recording.webm');
    formData.append('section_name', sectionName);

    const response = await api.post('/transcribe', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  /**
   * Check transcription service health
   */
  async checkHealth() {
    const response = await api.get('/transcribe/health');
    return response.data;
  },
};
