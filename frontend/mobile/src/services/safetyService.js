import AsyncStorage from '@react-native-async-storage/async-storage';
import Geolocation from '@react-native-community/geolocation';

class SafetyService {
  constructor() {
    this.SOS_ENDPOINT = '/safety/sos';
    this.EMERGENCY_CONTACTS_KEY = 'emergency_contacts';
    this.SOS_HISTORY_KEY = 'sos_history';
  }

  // Send SOS alert to backend
  async sendSOS(location, message = '') {
    try {
      const sosData = {
        location: {
          latitude: location.latitude,
          longitude: location.longitude,
          accuracy: location.accuracy
        },
        message: message,
        timestamp: new Date().toISOString(),
        deviceId: await this.getDeviceId()
      };

      // In a real implementation, this would call your API
      // const response = await api.post(this.SOS_ENDPOINT, sosData);
      
      // For now, we'll simulate the API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Save to local history
      await this.saveSOStoHistory(sosData);
      
      return { success: true, data: sosData };
    } catch (error) {
      console.error('Error sending SOS:', error);
      return { success: false, error: error.message };
    }
  }

  // Get emergency contacts from storage
  async getEmergencyContacts() {
    try {
      const contacts = await AsyncStorage.getItem(this.EMERGENCY_CONTACTS_KEY);
      return contacts ? JSON.parse(contacts) : [];
    } catch (error) {
      console.error('Error getting emergency contacts:', error);
      return [];
    }
  }

  // Save emergency contacts to storage
  async saveEmergencyContacts(contacts) {
    try {
      await AsyncStorage.setItem(this.EMERGENCY_CONTACTS_KEY, JSON.stringify(contacts));
      return true;
    } catch (error) {
      console.error('Error saving emergency contacts:', error);
      return false;
    }
  }

  // Add emergency contact
  async addEmergencyContact(contact) {
    try {
      const contacts = await this.getEmergencyContacts();
      const newContact = {
        id: Date.now(),
        ...contact
      };
      const updatedContacts = [...contacts, newContact];
      await this.saveEmergencyContacts(updatedContacts);
      return newContact;
    } catch (error) {
      console.error('Error adding emergency contact:', error);
      return null;
    }
  }

  // Remove emergency contact
  async removeEmergencyContact(contactId) {
    try {
      const contacts = await this.getEmergencyContacts();
      const updatedContacts = contacts.filter(contact => contact.id !== contactId);
      await this.saveEmergencyContacts(updatedContacts);
      return true;
    } catch (error) {
      console.error('Error removing emergency contact:', error);
      return false;
    }
  }

  // Get SOS history
  async getSOSHistory() {
    try {
      const history = await AsyncStorage.getItem(this.SOS_HISTORY_KEY);
      return history ? JSON.parse(history) : [];
    } catch (error) {
      console.error('Error getting SOS history:', error);
      return [];
    }
  }

  // Save SOS to history
  async saveSOStoHistory(sosData) {
    try {
      const history = await this.getSOSHistory();
      const updatedHistory = [sosData, ...history.slice(0, 49)]; // Keep last 50 records
      await AsyncStorage.setItem(this.SOS_HISTORY_KEY, JSON.stringify(updatedHistory));
      return true;
    } catch (error) {
      console.error('Error saving SOS to history:', error);
      return false;
    }
  }

  // Get current location
  getCurrentLocation() {
    return new Promise((resolve, reject) => {
      Geolocation.getCurrentPosition(
        (position) => {
          resolve({
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
            accuracy: position.coords.accuracy
          });
        },
        (error) => {
          reject(error);
        },
        { enableHighAccuracy: true, timeout: 15000, maximumAge: 10000 }
      );
    });
  }

  // Get device ID (simplified version)
  async getDeviceId() {
    try {
      // In a real app, you would use a library like react-native-device-info
      const deviceId = await AsyncStorage.getItem('device_id');
      if (deviceId) return deviceId;
      
      // Generate a simple device ID
      const newDeviceId = 'device_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
      await AsyncStorage.setItem('device_id', newDeviceId);
      return newDeviceId;
    } catch (error) {
      console.error('Error getting device ID:', error);
      return 'unknown_device';
    }
  }

  // Check if location services are enabled
  async checkLocationServices() {
    // In a real implementation, you would check actual location services status
    return true;
  }
}

export default new SafetyService();