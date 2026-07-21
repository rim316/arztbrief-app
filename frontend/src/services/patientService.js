/**
 * Patient Service
 */

import api from './api';

export const patientService = {
  /**
   * List patients with optional search
   */
  async list(search = '', skip = 0, limit = 100) {
    const params = { skip, limit };
    if (search) params.search = search;
    const response = await api.get('/patients', { params });
    return response.data;
  },

  /**
   * Get patient by ID
   */
  async get(id) {
    const response = await api.get(`/patients/${id}`);
    return response.data;
  },

  /**
   * Create new patient
   */
  async create(patientData) {
    const response = await api.post('/patients', patientData);
    return response.data;
  },

  /**
   * Update patient
   */
  async update(id, patientData) {
    const response = await api.put(`/patients/${id}`, patientData);
    return response.data;
  },

  /**
   * Delete patient
   */
  async delete(id) {
    await api.delete(`/patients/${id}`);
  },
};
