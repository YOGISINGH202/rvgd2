// frontend/mobile/src/hooks/useItinerary.js
import { useState, useEffect } from 'react';
import { apiClient } from '../services/apiClient';

export const useItinerary = (itineraryId) => {
  const [itinerary, setItinerary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (itineraryId) {
      fetchItinerary(itineraryId);
    }
  }, [itineraryId]);

  const fetchItinerary = async (id) => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiClient.get(`/itineraries/${id}`);
      setItinerary(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch itinerary');
    } finally {
      setLoading(false);
    }
  };

  const createItinerary = async (itineraryData) => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiClient.post('/itineraries', itineraryData);
      setItinerary(response.data);
      return response.data;
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create itinerary');
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const updateItinerary = async (id, itineraryData) => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiClient.put(`/itineraries/${id}`, itineraryData);
      setItinerary(response.data);
      return response.data;
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update itinerary');
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const addItineraryItem = async (itineraryId, itemData) => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiClient.post(`/itineraries/${itineraryId}/items`, itemData);
      // Refresh itinerary to get updated items
      await fetchItinerary(itineraryId);
      return response.data;
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add item');
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const updateItineraryItem = async (itemId, itemData) => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiClient.put(`/itineraries/items/${itemId}`, itemData);
      // Refresh current itinerary
      if (itinerary) {
        await fetchItinerary(itinerary.id);
      }
      return response.data;
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update item');
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const deleteItineraryItem = async (itemId) => {
    setLoading(true);
    setError(null);
    try {
      await apiClient.delete(`/itineraries/items/${itemId}`);
      // Refresh current itinerary
      if (itinerary) {
        await fetchItinerary(itinerary.id);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete item');
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const reorderItineraryItems = async (itineraryId, reorderData) => {
    setLoading(true);
    setError(null);
    try {
      await apiClient.put(`/itineraries/${itineraryId}/items/reorder`, reorderData);
      // Refresh itinerary to get reordered items
      await fetchItinerary(itineraryId);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to reorder items');
      throw err;
    } finally {
      setLoading(false);
    }
  };

  return {
    itinerary,
    loading,
    error,
    createItinerary,
    updateItinerary,
    addItineraryItem,
    updateItineraryItem,
    deleteItineraryItem,
    reorderItineraryItems,
    fetchItinerary
  };
};
