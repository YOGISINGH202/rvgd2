import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

const API_BASE_URL = 'http://10.0.2.2:8000/api/v1'; // Android emulator localhost

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  async (config) => {
    try {
      const token = await AsyncStorage.getItem('user_token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    } catch (error) {
      console.error('Error getting auth token:', error);
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      AsyncStorage.removeItem('user_token');
      // You might want to redirect to login screen
    }
    return Promise.reject(error);
  }
);

// Safety-related API calls
export const safetyAPI = {
  sendSOS: (sosData) => apiClient.post('/safety/sos', sosData),
  getEmergencyContacts: () => apiClient.get('/safety/emergency-contacts'),
  addEmergencyContact: (contact) => apiClient.post('/safety/emergency-contacts', contact),
  removeEmergencyContact: (contactId) => apiClient.delete(`/safety/emergency-contacts/${contactId}`),
};

export default apiClient;