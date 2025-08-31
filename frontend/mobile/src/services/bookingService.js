// frontend/mobile/src/services/bookingService.js
import axios from './apiClient';

class BookingService {
  async getBookings(status = null) {
    try {
      const params = status ? { status } : {};
      const response = await axios.get('/bookings', { params });
      return response.data;
    } catch (error) {
      console.error('Error fetching bookings:', error);
      throw error;
    }
  }

  async getBookingById(bookingId) {
    try {
      const response = await axios.get(`/bookings/${bookingId}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching booking:', error);
      throw error;
    }
  }

  async createBooking(bookingData) {
    try {
      const response = await axios.post('/bookings', bookingData);
      return response.data;
    } catch (error) {
      console.error('Error creating booking:', error);
      throw error;
    }
  }

  async updateBooking(bookingId, bookingData) {
    try {
      const response = await axios.put(`/bookings/${bookingId}`, bookingData);
      return response.data;
    } catch (error) {
      console.error('Error updating booking:', error);
      throw error;
    }
  }

  async confirmBooking(bookingId) {
    try {
      const response = await axios.post(`/bookings/${bookingId}/confirm`);
      return response.data;
    } catch (error) {
      console.error('Error confirming booking:', error);
      throw error;
    }
  }

  async cancelBooking(bookingId, reason = null) {
    try {
      const data = reason ? { reason } : {};
      const response = await axios.post(`/bookings/${bookingId}/cancel`, data);
      return response.data;
    } catch (error) {
      console.error('Error canceling booking:', error);
      throw error;
    }
  }

  async completeBooking(bookingId) {
    try {
      const response = await axios.post(`/bookings/${bookingId}/complete`);
      return response.data;
    } catch (error) {
      console.error('Error completing booking:', error);
      throw error;
    }
  }

  async getUpcomingBookings() {
    try {
      const response = await axios.get('/bookings/upcoming');
      return response.data;
    } catch (error) {
      console.error('Error fetching upcoming bookings:', error);
      throw error;
    }
  }
}

export default new BookingService();