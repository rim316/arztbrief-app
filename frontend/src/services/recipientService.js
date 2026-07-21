/**
 * Recipient Service
 */

import api from './api';

export const recipientService = {
  /**
   * List recipients with optional filters
   */
  async list(search = '', recipientType = null, skip = 0, limit = 100) {
    const params = { skip, limit };
    if (search) params.search = search;
    if (recipientType) params.recipient_type = recipientType;
    const response = await api.get('/recipients', { params });
    return response.data;
  },

  /**
   * Get recipient by ID
   */
  async get(id) {
    const response = await api.get(`/recipients/${id}`);
    return response.data;
  },

  /**
   * Create new recipient
   */
  async create(recipientData) {
    const response = await api.post('/recipients', recipientData);
    return response.data;
  },

  /**
   * Update recipient
   */
  async update(id, recipientData) {
    const response = await api.put(`/recipients/${id}`, recipientData);
    return response.data;
  },

  /**
   * Delete recipient
   */
  async delete(id) {
    await api.delete(`/recipients/${id}`);
  },
};
