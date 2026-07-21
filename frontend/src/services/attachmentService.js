/**
 * Attachment Service
 */

import api from './api';

export const attachmentService = {
  /**
   * Upload an attachment
   */
  async upload(letterId, file, description = '') {
    const formData = new FormData();
    formData.append('letter_id', letterId);
    formData.append('file', file);
    formData.append('description', description);

    const response = await api.post('/attachments', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  /**
   * List attachments for a letter
   */
  async listForLetter(letterId) {
    const response = await api.get(`/attachments/letter/${letterId}`);
    return response.data;
  },

  /**
   * Delete an attachment
   */
  async delete(attachmentId) {
    const response = await api.delete(`/attachments/${attachmentId}`);
    return response.data;
  },

  /**
   * Get download URL for an attachment
   */
  getDownloadUrl(attachmentId) {
    return `/api/attachments/${attachmentId}`;
  }
};
