// frontend/mobile/src/services/guideService.js
import axios from './apiClient';

class GuideService {
  async getGuides(verifiedOnly = true) {
    try {
      const response = await axios.get(`/guides?verified_only=${verifiedOnly}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching guides:', error);
      throw error;
    }
  }

  async searchGuides(query, language = null) {
    try {
      const params = { query };
      if (language) params.language = language;
      
      const response = await axios.get('/guides/search', { params });
      return response.data;
    } catch (error) {
      console.error('Error searching guides:', error);
      throw error;
    }
  }

  async getTopRatedGuides(limit = 10) {
    try {
      const response = await axios.get(`/guides/top-rated?limit=${limit}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching top rated guides:', error);
      throw error;
    }
  }

  async getGuideById(guideId) {
    try {
      const response = await axios.get(`/guides/${guideId}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching guide:', error);
      throw error;
    }
  }

  async createGuide(guideData) {
    try {
      const response = await axios.post('/guides', guideData);
      return response.data;
    } catch (error) {
      console.error('Error creating guide:', error);
      throw error;
    }
  }

  async updateGuide(guideId, guideData) {
    try {
      const response = await axios.put(`/guides/${guideId}`, guideData);
      return response.data;
    } catch (error) {
      console.error('Error updating guide:', error);
      throw error;
    }
  }

  async verifyGuide(guideId) {
    try {
      const response = await axios.post(`/guides/${guideId}/verify`);
      return response.data;
    } catch (error) {
      console.error('Error verifying guide:', error);
      throw error;
    }
  }
}

export default new GuideService();