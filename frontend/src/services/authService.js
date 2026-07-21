/**
 * Authentication Service
 */

import api, { setAuthCredentials, clearAuthCredentials } from './api';

export const authService = {
  /**
   * Login user
   */
  async login(username, password) {
    const response = await api.post('/auth/login', { username, password });
    // Set credentials for future requests
    setAuthCredentials(username, password);
    return response.data;
  },

  /**
   * Get current user info
   */
  async getCurrentUser() {
    const response = await api.get('/auth/me');
    return response.data;
  },

  /**
   * Logout user
   */
  async logout() {
    const response = await api.post('/auth/logout');
    clearAuthCredentials();
    return response.data;
  },
};
