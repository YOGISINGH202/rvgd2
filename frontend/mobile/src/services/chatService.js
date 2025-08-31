// mobile/src/services/chatService.js
import axios from './apiClient';

class ChatService {
  async getChatHistory(user1Id, user2Id, limit = 50, offset = 0) {
    try {
      const response = await axios.get(`/chat/messages`, {
        params: { user1_id: user1Id, user2_id: user2Id, limit, offset }
      });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to fetch chat history');
    }
  }

  async getBookingChatHistory(bookingId) {
    try {
      const response = await axios.get(`/chat/messages/booking/${bookingId}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to fetch booking chat');
    }
  }

  async sendMessage(messageData) {
    try {
      const response = await axios.post(`/chat/messages`, messageData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to send message');
    }
  }

  async getUnreadCount(userId) {
    try {
      const response = await axios.get(`/chat/unread-count/${userId}`);
      return response.data.unread_count;
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Failed to fetch unread count');
    }
  }
}

export default new ChatService();
