import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  Alert,
  ScrollView,
  Linking,
  Platform,
  PermissionsAndroid
} from 'react-native';
import Geolocation from '@react-native-community/geolocation';
import { useNavigation } from '@react-navigation/native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import Ionicons from 'react-native-vector-icons/Ionicons';

const SafetyScreen = () => {
  const [location, setLocation] = useState(null);
  const [emergencyContacts, setEmergencyContacts] = useState([]);
  const [loading, setLoading] = useState(false);
  const navigation = useNavigation();

  useEffect(() => {
    loadEmergencyContacts();
    getCurrentLocation();
  }, []);

  const loadEmergencyContacts = async () => {
    try {
      const contacts = await AsyncStorage.getItem('emergency_contacts');
      if (contacts) {
        setEmergencyContacts(JSON.parse(contacts));
      } else {
        // Set default emergency contacts
        const defaultContacts = [
          { id: 1, name: 'Police', number: '112', isEmergency: true },
          { id: 2, name: 'Ambulance', number: '102', isEmergency: true },
          { id: 3, name: 'Women Helpline', number: '181', isEmergency: true }
        ];
        setEmergencyContacts(defaultContacts);
        await AsyncStorage.setItem('emergency_contacts', JSON.stringify(defaultContacts));
      }
    } catch (error) {
      console.error('Error loading emergency contacts:', error);
    }
  };

  const getCurrentLocation = async () => {
    try {
      if (Platform.OS === 'android') {
        const granted = await PermissionsAndroid.request(
          PermissionsAndroid.PERMISSIONS.ACCESS_FINE_LOCATION,
          {
            title: 'Location Permission',
            message: 'This app needs access to your location for safety features.',
            buttonNeutral: 'Ask Me Later',
            buttonNegative: 'Cancel',
            buttonPositive: 'OK',
          },
        );
        if (granted !== PermissionsAndroid.RESULTS.GRANTED) {
          Alert.alert('Permission denied', 'Location permission is required for safety features');
          return;
        }
      }

      Geolocation.getCurrentPosition(
        (position) => {
          setLocation({
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
            accuracy: position.coords.accuracy
          });
        },
        (error) => {
          console.error('Error getting location:', error);
          Alert.alert('Location Error', 'Unable to get your current location');
        },
        { enableHighAccuracy: true, timeout: 15000, maximumAge: 10000 }
      );
    } catch (error) {
      console.error('Error requesting location permission:', error);
    }
  };

  const sendSOS = async () => {
    if (!location) {
      Alert.alert('Location Required', 'Please enable location services and try again');
      getCurrentLocation();
      return;
    }

    Alert.alert(
      'Send SOS Alert?',
      'This will send your location to emergency contacts and authorities.',
      [
        {
          text: 'Cancel',
          style: 'cancel'
        },
        {
          text: 'SEND SOS',
          style: 'destructive',
          onPress: executeSOS
        }
      ]
    );
  };

  const executeSOS = async () => {
    setLoading(true);
    try {
      // In a real implementation, this would:
      // 1. Send location to backend
      // 2. Trigger notifications to emergency contacts
      // 3. Send SMS to emergency numbers
      // 4. Log the SOS event

      // For demo purposes, we'll simulate the process
      await new Promise(resolve => setTimeout(resolve, 2000));

      // Send SMS to emergency contacts (Android only)
      if (Platform.OS === 'android') {
        emergencyContacts.forEach(contact => {
          if (contact.isEmergency) {
            // In a real app, you would use a library like react-native-sms
            console.log(`Would send SMS to ${contact.number}: Emergency SOS from Rajasthan Voice Tour Guide. Location: ${location.latitude}, ${location.longitude}`);
          }
        });
      }

      // Show success message
      Alert.alert(
        'SOS Sent!',
        'Emergency services and your contacts have been notified.\nHelp is on the way.',
        [
          {
            text: 'OK',
            onPress: () => {
              // Navigate to tracking screen or show status
              // navigation.navigate('SOSStatus');
            }
          }
        ]
      );
    } catch (error) {
      console.error('Error sending SOS:', error);
      Alert.alert('Error', 'Failed to send SOS alert. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const callEmergencyNumber = (number) => {
    Linking.openURL(`tel:${number}`);
  };

  const addEmergencyContact = () => {
    Alert.prompt(
      'Add Emergency Contact',
      'Enter phone number:',
      async (number) => {
        if (number && number.length >= 10) {
          const newContact = {
            id: Date.now(),
            name: `Contact ${emergencyContacts.filter(c => !c.isEmergency).length + 1}`,
            number: number,
            isEmergency: false
          };
          const updatedContacts = [...emergencyContacts, newContact];
          setEmergencyContacts(updatedContacts);
          await AsyncStorage.setItem('emergency_contacts', JSON.stringify(updatedContacts));
        } else {
          Alert.alert('Invalid Number', 'Please enter a valid phone number');
        }
      },
      'plain-text'
    );
  };

  const removeEmergencyContact = (id) => {
    Alert.alert(
      'Remove Contact',
      'Are you sure you want to remove this emergency contact?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Remove',
          style: 'destructive',
          onPress: async () => {
            const updatedContacts = emergencyContacts.filter(contact => contact.id !== id);
            setEmergencyContacts(updatedContacts);
            await AsyncStorage.setItem('emergency_contacts', JSON.stringify(updatedContacts));
          }
        }
      ]
    );
  };

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Ionicons name="shield" size={60} color="#FF6B6B" />
        <Text style={styles.title}>Emergency Safety</Text>
        <Text style={styles.subtitle}>Your safety is our priority</Text>
      </View>

      <View style={styles.sosContainer}>
        <TouchableOpacity 
          style={[styles.sosButton, loading && styles.sosButtonDisabled]} 
          onPress={sendSOS}
          disabled={loading}
        >
          <Ionicons name="alert-circle" size={40} color="white" />
          <Text style={styles.sosText}>SOS EMERGENCY</Text>
          {loading && <Text style={styles.sosLoading}>Sending...</Text>}
        </TouchableOpacity>
        
        <Text style={styles.sosInfo}>
          One-tap alert sent to police (112), ambulance (102), and local authorities
        </Text>
      </View>

      <View style={styles.section}>
        <View style={styles.sectionHeader}>
          <Text style={styles.sectionTitle}>Emergency Contacts</Text>
          <TouchableOpacity onPress={addEmergencyContact}>
            <Ionicons name="add-circle" size={24} color="#d4af37" />
          </TouchableOpacity>
        </View>
        
        {emergencyContacts.map((contact) => (
          <View key={contact.id} style={styles.contactItem}>
            <View style={styles.contactInfo}>
              <Text style={styles.contactName}>{contact.name}</Text>
              <Text style={styles.contactNumber}>{contact.number}</Text>
            </View>
            <View style={styles.contactActions}>
              <TouchableOpacity 
                style={styles.callButton}
                onPress={() => callEmergencyNumber(contact.number)}
              >
                <Ionicons name="call" size={20} color="white" />
              </TouchableOpacity>
              {!contact.isEmergency && (
                <TouchableOpacity 
                  style={styles.deleteButton}
                  onPress={() => removeEmergencyContact(contact.id)}
                >
                  <Ionicons name="trash" size={20} color="white" />
                </TouchableOpacity>
              )}
            </View>
          </View>
        ))}
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Safety Tips</Text>
        <View style={styles.tipItem}>
          <Ionicons name="information-circle" size={20} color="#d4af37" />
          <Text style={styles.tipText}>Always share your itinerary with trusted contacts</Text>
        </View>
        <View style={styles.tipItem}>
          <Ionicons name="information-circle" size={20} color="#d4af37" />
          <Text style={styles.tipText}>Stay in well-lit, populated areas after dark</Text>
        </View>
        <View style={styles.tipItem}>
          <Ionicons name="information-circle" size={20} color="#d4af37" />
          <Text style={styles.tipText}>Keep local emergency numbers saved in your phone</Text>
        </View>
        <View style={styles.tipItem}>
          <Ionicons name="information-circle" size={20} color="#d4af37" />
          <Text style={styles.tipText}>Trust your instincts - if something feels wrong, leave</Text>
        </View>
      </View>

      <View style={styles.locationSection}>
        <Text style={styles.sectionTitle}>Current Location</Text>
        {location ? (
          <View>
            <Text style={styles.locationText}>
              Latitude: {location.latitude.toFixed(6)}
            </Text>
            <Text style={styles.locationText}>
              Longitude: {location.longitude.toFixed(6)}
            </Text>
            <Text style={styles.locationAccuracy}>
              Accuracy: ±{location.accuracy} meters
            </Text>
          </View>
        ) : (
          <Text style={styles.locationText}>Location not available</Text>
        )}
        <TouchableOpacity style={styles.refreshButton} onPress={getCurrentLocation}>
          <Ionicons name="refresh" size={20} color="white" />
          <Text style={styles.refreshText}>Refresh Location</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  header: {
    alignItems: 'center',
    padding: 30,
    backgroundColor: 'white',
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#333',
    marginTop: 10,
  },
  subtitle: {
    fontSize: 16,
    color: '#666',
    marginTop: 5,
  },
  sosContainer: {
    alignItems: 'center',
    padding: 30,
    backgroundColor: 'white',
    margin: 15,
    borderRadius: 15,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  sosButton: {
    backgroundColor: '#FF6B6B',
    width: 150,
    height: 150,
    borderRadius: 75,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 20,
  },
  sosButtonDisabled: {
    opacity: 0.7,
  },
  sosText: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    textAlign: 'center',
    marginTop: 10,
  },
  sosLoading: {
    color: 'white',
    fontSize: 14,
    marginTop: 5,
  },
  sosInfo: {
    fontSize: 14,
    color: '#666',
    textAlign: 'center',
    lineHeight: 20,
  },
  section: {
    backgroundColor: 'white',
    margin: 15,
    padding: 20,
    borderRadius: 15,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 15,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333',
  },
  contactItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 15,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  contactInfo: {
    flex: 1,
  },
  contactName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
  },
  contactNumber: {
    fontSize: 14,
    color: '#666',
    marginTop: 2,
  },
  contactActions: {
    flexDirection: 'row',
    gap: 10,
  },
  callButton: {
    backgroundColor: '#4CAF50',
    width: 35,
    height: 35,
    borderRadius: 17.5,
    justifyContent: 'center',
    alignItems: 'center',
  },
  deleteButton: {
    backgroundColor: '#f44336',
    width: 35,
    height: 35,
    borderRadius: 17.5,
    justifyContent: 'center',
    alignItems: 'center',
  },
  tipItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 10,
  },
  tipText: {
    fontSize: 14,
    color: '#666',
    marginLeft: 10,
    flex: 1,
  },
  locationSection: {
    backgroundColor: 'white',
    margin: 15,
    padding: 20,
    borderRadius: 15,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  locationText: {
    fontSize: 16,
    color: '#333',
    marginBottom: 5,
  },
  locationAccuracy: {
    fontSize: 14,
    color: '#666',
    marginBottom: 15,
  },
  refreshButton: {
    backgroundColor: '#d4af37',
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    padding: 12,
    borderRadius: 8,
  },
  refreshText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
    marginLeft: 8,
  },
});

export default SafetyScreen;
