// frontend/mobile/src/screens/GuideDetailScreen.js
import React, { useState, useContext } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Image,
  TouchableOpacity,
  Alert,
  ActivityIndicator,
  Linking,
  TextInput
} from 'react-native';
import Ionicons from 'react-native-vector-icons/Ionicons';
import { useRoute, useNavigation } from '@react-navigation/native';
import DateTimePicker from '@react-native-community/datetimepicker';

import bookingService from '../services/bookingService';
import { AuthContext } from '../context/AuthContext';

const GuideDetailScreen = () => {
  const route = useRoute();
  const navigation = useNavigation();
  const { guide } = route.params;
  const { user } = useContext(AuthContext);
  
  const [showDatePicker, setShowDatePicker] = useState(false);
  const [showTimePicker, setShowTimePicker] = useState(false);
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [selectedTime, setSelectedTime] = useState(new Date());
  const [duration, setDuration] = useState(2); // hours
  const [loading, setLoading] = useState(false);
  const [bookingNotes, setBookingNotes] = useState('');

  const formatDateForAPI = (date, time) => {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const hours = String(time.getHours()).padStart(2, '0');
    const minutes = String(time.getMinutes()).padStart(2, '0');
    const seconds = '00';
    
    return `${year}-${month}-${day}T${hours}:${minutes}:${seconds}Z`;
  };

  const calculateEndTime = (startTime, durationHours) => {
    const endTime = new Date(startTime);
    endTime.setHours(endTime.getHours() + durationHours);
    return endTime;
  };

  const handleBookGuide = async () => {
    if (!user) {
      Alert.alert('Authentication Required', 'Please log in to book a guide.');
      return;
    }

    const startTime = new Date(selectedDate);
    startTime.setHours(selectedTime.getHours());
    startTime.setMinutes(selectedTime.getMinutes());
    
    const endTime = calculateEndTime(startTime, duration);
    
    const bookingData = {
      guide_id: guide.id,
      user_id: user.id,
      start_time: formatDateForAPI(selectedDate, selectedTime),
      end_time: formatDateForAPI(endTime, selectedTime),
      duration_hours: duration,
      amount: guide.hourly_rate * duration,
      currency: 'INR',
      notes: bookingNotes,
    };

    setLoading(true);
    try {
      const response = await bookingService.createBooking(bookingData);
      Alert.alert(
        'Booking Request Sent',
        'Your booking request has been sent to the guide. You will be notified once confirmed.',
        [
          {
            text: 'View Booking',
            onPress: () => navigation.navigate('BookingDetail', { booking: response }),
          },
          {
            text: 'OK',
            onPress: () => navigation.goBack(),
          },
        ]
      );
    } catch (error) {
      console.error('Booking error:', error);
      Alert.alert(
        'Booking Failed',
        error.response?.data?.detail || 'Failed to create booking. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  const renderRating = (rating) => {
    const stars = [];
    const fullStars = Math.floor(rating);
    const hasHalfStar = rating % 1 !== 0;
    
    for (let i = 0; i < fullStars; i++) {
      stars.push(<Ionicons key={`full-${i}`} name="star" size={20} color="#FFD700" />);
    }
    
    if (hasHalfStar) {
      stars.push(<Ionicons key="half" name="star-half" size={20} color="#FFD700" />);
    }
    
    const emptyStars = 5 - Math.ceil(rating);
    for (let i = 0; i < emptyStars; i++) {
      stars.push(<Ionicons key={`empty-${i}`} name="star-outline" size={20} color="#FFD700" />);
    }
    
    return <View style={styles.starsContainer}>{stars}</View>;
  };

  const renderLanguages = (languages) => {
    if (!languages) return null;
    
    return (
      <View style={styles.languagesContainer}>
        <Ionicons name="language" size={16} color="#666" />
        <Text style={styles.languagesText}>{languages}</Text>
      </View>
    );
  };

  const renderSpecialities = (specialities) => {
    if (!specialities) return null;
    
    const specs = specialities.split(',').map(spec => spec.trim());
    
    return (
      <View style={styles.specialitiesContainer}>
        <Text style={styles.sectionTitle}>Specialities</Text>
        <View style={styles.chipsContainer}>
          {specs.map((spec, index) => (
            <View key={index} style={styles.chip}>
              <Text style={styles.chipText}>{spec}</Text>
            </View>
          ))}
        </View>
      </View>
    );
  };

  return (
    <ScrollView style={styles.container}>
      {/* Header with Guide Info */}
      <View style={styles.header}>
        {guide.profile_image_url ? (
          <Image source={{ uri: guide.profile_image_url }} style={styles.avatar} />
        ) : (
          <View style={styles.avatarPlaceholder}>
            <Ionicons name="person" size={48} color="#888" />
          </View>
        )}
        
        <View style={styles.guideInfo}>
          <Text style={styles.guideName}>{guide.name}</Text>
          {renderRating(guide.rating)}
          <Text style={styles.bookingCount}>{guide.total_bookings} bookings</Text>
          
          {guide.is_verified && (
            <View style={styles.verifiedBadge}>
              <Ionicons name="checkmark-circle" size={16} color="#4CAF50" />
              <Text style={styles.verifiedText}>Verified Guide</Text>
            </View>
          )}
        </View>
      </View>

      {/* Bio Section */}
      {guide.bio && (
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>About</Text>
          <Text style={styles.bioText}>{guide.bio}</Text>
        </View>
      )}

      {/* Languages */}
      {guide.languages && (
        <View style={styles.section}>
          {renderLanguages(guide.languages)}
        </View>
      )}

      {/* Experience */}
      <View style={styles.section}>
        <View style={styles.experienceContainer}>
          <Ionicons name="briefcase" size={16} color="#666" />
          <Text style={styles.experienceText}>
            {guide.years_of_experience} years of experience
          </Text>
        </View>
        
        {guide.hourly_rate && (
          <View style={styles.rateContainer}>
            <Text style={styles.rateLabel}>Rate:</Text>
            <Text style={styles.rateValue}>₹{guide.hourly_rate}/hour</Text>
          </View>
        )}
      </View>

      {/* Specialities */}
      {guide.specialities && renderSpecialities(guide.specialities)}

      {/* Booking Section */}
      <View style={styles.bookingSection}>
        <Text style={styles.sectionTitle}>Book This Guide</Text>
        
        {/* Date Selection */}
        <View style={styles.inputGroup}>
          <Text style={styles.label}>Date</Text>
          <TouchableOpacity
            style={styles.dateButton}
            onPress={() => setShowDatePicker(true)}
          >
            <Text style={styles.dateText}>
              {selectedDate.toLocaleDateString()}
            </Text>
            <Ionicons name="calendar" size={20} color="#666" />
          </TouchableOpacity>
        </View>

        {/* Time Selection */}
        <View style={styles.inputGroup}>
          <Text style={styles.label}>Time</Text>
          <TouchableOpacity
            style={styles.dateButton}
            onPress={() => setShowTimePicker(true)}
          >
            <Text style={styles.dateText}>
              {selectedTime.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </Text>
            <Ionicons name="time" size={20} color="#666" />
          </TouchableOpacity>
        </View>

        {/* Duration */}
        <View style={styles.inputGroup}>
          <Text style={styles.label}>Duration</Text>
          <View style={styles.durationContainer}>
            {[1, 2, 3, 4, 5].map((hours) => (
              <TouchableOpacity
                key={hours}
                style={[
                  styles.durationButton,
                  duration === hours && styles.selectedDurationButton,
                ]}
                onPress={() => setDuration(hours)}
              >
                <Text
                  style={[
                    styles.durationText,
                    duration === hours && styles.selectedDurationText,
                  ]}
                >
                  {hours}h
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>

        {/* Notes */}
        <View style={styles.inputGroup}>
          <Text style={styles.label}>Notes (Optional)</Text>
          <TextInput
            style={styles.notesInput}
            placeholder="Any special requests or meeting point details..."
            value={bookingNotes}
            onChangeText={setBookingNotes}
            multiline
            numberOfLines={3}
          />
        </View>

        {/* Total Amount */}
        <View style={styles.totalContainer}>
          <Text style={styles.totalLabel}>Total</Text>
          <Text style={styles.totalAmount}>
            ₹{guide.hourly_rate * duration}
          </Text>
        </View>

        {/* Book Button */}
        <TouchableOpacity
          style={styles.bookButton}
          onPress={handleBookGuide}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color="#FFFFFF" />
          ) : (
            <Text style={styles.bookButtonText}>Book Guide</Text>
          )}
        </TouchableOpacity>
      </View>

      {/* Date Pickers */}
      {showDatePicker && (
        <DateTimePicker
          value={selectedDate}
          mode="date"
          display="default"
          onChange={(event, selectedDate) => {
            setShowDatePicker(false);
            if (selectedDate) {
              setSelectedDate(selectedDate);
            }
          }}
        />
      )}

      {showTimePicker && (
        <DateTimePicker
          value={selectedTime}
          mode="time"
          display="default"
          onChange={(event, selectedTime) => {
            setShowTimePicker(false);
            if (selectedTime) {
              setSelectedTime(selectedTime);
            }
          }}
        />
      )}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F8F8F8',
  },
  header: {
    backgroundColor: '#FFFFFF',
    padding: 20,
    flexDirection: 'row',
    alignItems: 'center',
    borderBottomWidth: 1,
    borderBottomColor: '#EEE',
  },
  avatar: {
    width: 80,
    height: 80,
    borderRadius: 40,
    marginRight: 16,
  },
  avatarPlaceholder: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: '#F5F5F5',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 16,
  },
  guideInfo: {
    flex: 1,
  },
  guideName: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 4,
  },
  starsContainer: {
    flexDirection: 'row',
    marginBottom: 4,
  },
  bookingCount: {
    fontSize: 14,
    color: '#666',
    marginBottom: 8,
  },
  verifiedBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#E8F5E9',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
    alignSelf: 'flex-start',
  },
  verifiedText: {
    fontSize: 12,
    color: '#4CAF50',
    fontWeight: '600',
    marginLeft: 4,
  },
  section: {
    backgroundColor: '#FFFFFF',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#EEE',
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 12,
  },
  bioText: {
    fontSize: 16,
    color: '#666',
    lineHeight: 24,
  },
  languagesContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  languagesText: {
    fontSize: 16,
    color: '#666',
    marginLeft: 8,
  },
  experienceContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 8,
  },
  experienceText: {
    fontSize: 16,
    color: '#666',
    marginLeft: 8,
  },
  rateContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  rateLabel: {
    fontSize: 16,
    color: '#666',
    marginRight: 8,
  },
  rateValue: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#D4AF37',
  },
  specialitiesContainer: {
    backgroundColor: '#FFFFFF',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#EEE',
  },
  chipsContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
  },
  chip: {
    backgroundColor: '#E0E0E0',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
    marginRight: 8,
    marginBottom: 8,
  },
  chipText: {
    fontSize: 14,
    color: '#666',
  },
  bookingSection: {
    backgroundColor: '#FFFFFF',
    padding: 20,
    marginTop: 16,
  },
  inputGroup: {
    marginBottom: 20,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
    marginBottom: 8,
  },
  dateButton: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#DDD',
    borderRadius: 8,
    padding: 16,
    backgroundColor: '#FAFAFA',
  },
  dateText: {
    fontSize: 16,
    color: '#333',
  },
  durationContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  durationButton: {
    flex: 1,
    alignItems: 'center',
    paddingVertical: 12,
    borderWidth: 1,
    borderColor: '#DDD',
    borderRadius: 8,
    marginHorizontal: 4,
  },
  selectedDurationButton: {
    backgroundColor: '#D4AF37',
    borderColor: '#D4AF37',
  },
  durationText: {
    fontSize: 16,
    color: '#666',
  },
  selectedDurationText: {
    color: '#FFFFFF',
  },
  notesInput: {
    borderWidth: 1,
    borderColor: '#DDD',
    borderRadius: 8,
    padding: 16,
    fontSize: 16,
    textAlignVertical: 'top',
    backgroundColor: '#FAFAFA',
    minHeight: 80,
  },
  totalContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 16,
    borderTopWidth: 1,
    borderTopColor: '#EEE',
    borderBottomWidth: 1,
    borderBottomColor: '#EEE',
    marginBottom: 20,
  },
  totalLabel: {
    fontSize: 18,
    fontWeight: '600',
    color: '#333',
  },
  totalAmount: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#D4AF37',
  },
  bookButton: {
    backgroundColor: '#D4AF37',
    paddingVertical: 16,
    borderRadius: 8,
    alignItems: 'center',
  },
  bookButtonText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#FFFFFF',
  },
});

export default GuideDetailScreen;