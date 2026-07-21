/**
 * AI Service - Text enhancement and quality checks
 */

import api from './api';

export const aiService = {
  /**
   * Enhance text with AI (transform to professional medical German)
   */
  async enhanceText(section, rawText) {
    const response = await api.post('/ai/enhance', {
      section,
      raw_text: rawText,
    });
    return response.data;
  },

  /**
   * Generate subject line from diagnoses
   */
  async generateSubject(diagnoses, patientName) {
    const response = await api.post('/ai/subject', {
      diagnoses,
      patient_name: patientName,
    });
    return response.data;
  },

  /**
   * Check letter completeness
   */
  async checkCompleteness(letterId) {
    const response = await api.post('/ai/check-completeness', {
      letter_id: letterId,
    });
    return response.data;
  },

  /**
   * Check terminology consistency
   */
  async checkTerminology(letterId) {
    const response = await api.post('/ai/check-terminology', {
      letter_id: letterId,
    });
    return response.data;
  },

  /**
   * Check AI health status
   */
  async checkHealth() {
    const response = await api.get('/ai/health');
    return response.data;
  },
};
