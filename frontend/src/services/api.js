/**
 * API Client - Axios configuration and base client
 */

import axios from 'axios';

// Create axios instance with default config
const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Store auth credentials
let authCredentials = null;

// Set authentication credentials
export const setAuthCredentials = (username, password) => {
  authCredentials = { username, password };
  // Set Basic Auth header
  const token = btoa(`${username}:${password}`);
  api.defaults.headers.common['Authorization'] = `Basic ${token}`;
};

// Clear authentication
export const clearAuthCredentials = () => {
  authCredentials = null;
  delete api.defaults.headers.common['Authorization'];
};

// Get current credentials (for checking if logged in)
export const getAuthCredentials = () => authCredentials;

// Request interceptor - add auth header
api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Unauthorized - clear credentials
      clearAuthCredentials();
    }
    return Promise.reject(error);
  }
);

export default api;
