// frontend/mobile/src/services/itineraryService.js
import { apiClient } from './apiClient';

class ItineraryService {
  async createItinerary(itineraryData) {
    try {
      const response = await apiClient.post('/itineraries', itineraryData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to create itinerary');
    }
  }

  async getItinerary(itineraryId) {
    try {
      const response = await apiClient.get(`/itineraries/${itineraryId}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to fetch itinerary');
    }
  }

  async getUserItineraries() {
    try {
      const response = await apiClient.get('/itineraries');
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to fetch itineraries');
    }
  }

  async updateItinerary(itineraryId, itineraryData) {
    try {
      const response = await apiClient.put(`/itineraries/${itineraryId}`, itineraryData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to update itinerary');
    }
  }

  async deleteItinerary(itineraryId) {
    try {
      const response = await apiClient.delete(`/itineraries/${itineraryId}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to delete itinerary');
    }
  }

  async addItineraryItem(itineraryId, itemData) {
    try {
      const response = await apiClient.post(`/itineraries/${itineraryId}/items`, itemData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to add item');
    }
  }

  async updateItineraryItem(itemId, itemData) {
    try {
      const response = await apiClient.put(`/itineraries/items/${itemId}`, itemData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to update item');
    }
  }

  async deleteItineraryItem(itemId) {
    try {
      const response = await apiClient.delete(`/itineraries/items/${itemId}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to delete item');
    }
  }

  async reorderItineraryItems(itineraryId, reorderData) {
    try {
      const response = await apiClient.put(`/itineraries/${itineraryId}/items/reorder`, reorderData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to reorder items');
    }
  }
}

export default new ItineraryService();
