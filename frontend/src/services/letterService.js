/**
 * Letter Service
 */

import api from './api';

export const letterService = {
  /**
   * List letters with optional filters
   */
  async list(patientId = null, status = null, skip = 0, limit = 100) {
    const params = { skip, limit };
    if (patientId) params.patient_id = patientId;
    if (status) params.status = status;
    const response = await api.get('/letters', { params });
    return response.data;
  },

  /**
   * Get letter by ID
   */
  async get(id) {
    const response = await api.get(`/letters/${id}`);
    return response.data;
  },

  /**
   * Create new letter (draft)
   */
  async create(letterData) {
    const response = await api.post('/letters', letterData);
    return response.data;
  },

  /**
   * Update letter
   */
  async update(id, letterData) {
    const response = await api.put(`/letters/${id}`, letterData);
    return response.data;
  },

  /**
   * Approve letter
   */
  async approve(id) {
    const response = await api.post(`/letters/${id}/approve`);
    return response.data;
  },

  /**
   * Send letter
   */
  async send(id) {
    const response = await api.post(`/letters/${id}/send`);
    return response.data;
  },

  /**
   * Delete letter
   */
  async delete(id) {
    await api.delete(`/letters/${id}`);
  },

  /**
   * Get version history
   */
  async getVersions(id, sectionName = null) {
    const params = {};
    if (sectionName) params.section_name = sectionName;
    const response = await api.get(`/letters/${id}/versions`, { params });
    return response.data;
  },
};
