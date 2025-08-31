// frontend/mobile/src/services/socialService.js
import axios from 'axios';
import { API_BASE_URL } from '@env';

const API_URL = API_BASE_URL || 'http://localhost:8000';

class SocialService {
  // Get all posts
  async getPosts() {
    try {
      const response = await axios.get(`${API_URL}/social/posts`);
      return response.data;
    } catch (error) {
      console.error('Error fetching posts:', error);
      throw error;
    }
  }

  // Create a new post
  async createPost(userId, content, imageFile) {
    try {
      const formData = new FormData();
      formData.append('user_id', userId.toString());
      formData.append('content', content);
      
      if (imageFile) {
        formData.append('image', {
          uri: imageFile.uri,
          type: imageFile.type || 'image/jpeg',
          name: imageFile.fileName || 'photo.jpg',
        });
      }

      const response = await axios.post(`${API_URL}/social/posts`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      
      return response.data;
    } catch (error) {
      console.error('Error creating post:', error);
      throw error;
    }
  }

  // Like a post
  async likePost(postId, userId) {
    try {
      const response = await axios.post(`${API_URL}/social/posts/${postId}/like`, null, {
        params: { user_id: userId }
      });
      return response.data;
    } catch (error) {
      console.error('Error liking post:', error);
      throw error;
    }
  }

  // Unlike a post
  async unlikePost(postId, userId) {
    try {
      const response = await axios.delete(`${API_URL}/social/posts/${postId}/like`, {
        params: { user_id: userId }
      });
      return response.data;
    } catch (error) {
      console.error('Error unliking post:', error);
      throw error;
    }
  }

  // Add comment to post
  async addComment(postId, userId, content) {
    try {
      const response = await axios.post(`${API_URL}/social/posts/${postId}/comment`, {
        content: content
      }, {
        params: { user_id: userId }
      });
      return response.data;
    } catch (error) {
      console.error('Error adding comment:', error);
      throw error;
    }
  }

  // Get comments for post
  async getComments(postId) {
    try {
      const response = await axios.get(`${API_URL}/social/posts/${postId}/comments`);
      return response.data;
    } catch (error) {
      console.error('Error fetching comments:', error);
      throw error;
    }
  }

  // Get leaderboard
  async getLeaderboard(limit = 10) {
    try {
      const response = await axios.get(`${API_URL}/social/leaderboard`, {
        params: { limit }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching leaderboard:', error);
      throw error;
    }
  }

  // Get user badges
  async getUserBadges(userId) {
    try {
      const response = await axios.get(`${API_URL}/social/users/${userId}/badges`);
      return response.data;
    } catch (error) {
      console.error('Error fetching user badges:', error);
      throw error;
    }
  }

  // Get all badges
  async getBadges() {
    try {
      const response = await axios.get(`${API_URL}/social/badges`);
      return response.data;
    } catch (error) {
      console.error('Error fetching badges:', error);
      throw error;
    }
  }
}

export default new SocialService();
