// frontend/mobile/src/services/messageService.js
import axios from './apiClient';

class MessageService {
  async getMessages(senderId, receiverId, skip = 0, limit = 100) {
    try {
      const params = { sender_id: senderId, receiver_id: receiverId, skip, limit };
      const response = await axios.get('/messages', { params });
      return response.data;
    } catch (error) {
      console.error('Error fetching messages:', error);
      throw error;
    }
  }

  async getMessagesForBooking(bookingId, skip = 0, limit = 100) {
    try {
      const params = { booking_id: bookingId, skip, limit };
      const response = await axios.get('/messages', { params });
      return response.data;
    } catch (error) {
      console.error('Error fetching booking messages:', error);
      throw error;
    }
  }

  async sendMessage(messageData) {
    try {
      const response = await axios.post('/messages', messageData);
      return response.data;
    } catch (error) {
      console.error('Error sending message:', error);
      throw error;
    }
  }

  async markMessageAsRead(messageId) {
    try {
      const response = await axios.post(`/messages/${messageId}/read`);
      return response.data;
    } catch (error) {
      console.error('Error marking message as read:', error);
      throw error;
    }
  }

  async getUnreadMessagesCount() {
    try {
      const response = await axios.get('/messages/unread-count');
      return response.data.unread_count;
    } catch (error) {
      console.error('Error fetching unread messages count:', error);
      throw error;
    }
  }
}

export default new MessageService();