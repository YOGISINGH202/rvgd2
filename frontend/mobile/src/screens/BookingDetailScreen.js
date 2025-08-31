// frontend/mobile/src/screens/BookingDetailScreen.js
import React, { useState, useEffect, useContext } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
  ActivityIndicator,
  RefreshControl,
  TextInput
} from 'react-native';
import Ionicons from 'react-native-vector-icons/Ionicons';
import { useRoute, useNavigation } from '@react-navigation/native';
import { format } from 'date-fns';

import bookingService from '../services/bookingService';
import messageService from '../services/messageService';
import { AuthContext } from '../context/AuthContext';
import MessageBubble from '../components/MessageBubble';

const BookingDetailScreen = () => {
  const route = useRoute();
  const navigation = useNavigation();
  const { booking: initialBooking } = route.params;
  const { user } = useContext(AuthContext);
  
  const [booking, setBooking] = useState(initialBooking);
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [sendingMessage, setSendingMessage] = useState(false);

  useEffect(() => {
    loadMessages();
  }, [booking.id]);

  const loadMessages = async () => {
    try {
      const response = await messageService.getMessagesForBooking(booking.id);
      setMessages(response.messages || response);
    } catch (error) {
      console.error('Error loading messages:', error);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    try {
      await loadBooking();
      await loadMessages();
    } catch (error) {
      console.error('Error refreshing:', error);
    } finally {
      setRefreshing(false);
    }
  };

  const loadBooking = async () => {
    try {
      const response = await bookingService.getBookingById(booking.id);
      setBooking(response);
    } catch (error) {
      console.error('Error loading booking:', error);
    }
  };

  const handleConfirmBooking = async () => {
    Alert.alert(
      'Confirm Booking',
      'Are you sure you want to confirm this booking?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Confirm',
          onPress: async () => {
            setLoading(true);
            try {
              const response = await bookingService.confirmBooking(booking.id);
              setBooking(response.booking);
              Alert.alert('Success', 'Booking confirmed successfully!');
            } catch (error) {
              console.error('Error confirming booking:', error);
              Alert.alert('Error', 'Failed to confirm booking.');
            } finally {
              setLoading(false);
            }
          },
        },
      ]
    );
  };

  const handleCancelBooking = async () => {
    Alert.alert(
      'Cancel Booking',
      'Are you sure you want to cancel this booking?',
      [
        { text: 'No', style: 'cancel' },
        {
          text: 'Yes',
          onPress: async () => {
            setLoading(true);
            try {
              const response = await bookingService.cancelBooking(booking.id);
              setBooking(response.booking);
              Alert.alert('Success', 'Booking canceled successfully!');
            } catch (error) {
              console.error('Error canceling booking:', error);
              Alert.alert('Error', 'Failed to cancel booking.');
            } finally {
              setLoading(false);
            }
          },
        },
      ]
    );
  };

  const handleSendMessage = async () => {
    if (!newMessage.trim()) return;

    setSendingMessage(true);
    try {
      const messageData = {
        receiver_id: getOtherUserId(),
        booking_id: booking.id,
        content: newMessage.trim(),
      };

      await messageService.sendMessage(messageData);
      setNewMessage('');
      await loadMessages();
    } catch (error) {
      console.error('Error sending message:', error);
      Alert.alert('Error', 'Failed to send message.');
    } finally {
      setSendingMessage(false);
    }
  };

  const getOtherUserId = () => {
    if (user.id === booking.user_id) {
      return booking.guide.user_id;
    }
    return booking.user_id;
  };

  const getStatusColor = (status) => {
    switch (status.toLowerCase()) {
      case 'pending': return '#FF9800';
      case 'confirmed': return '#4CAF50';
      case 'completed': return '#2196F3';
      case 'canceled': return '#F44336';
      default: return '#9E9E9E';
    }
  };

  const getStatusText = (status) => {
    switch (status.toLowerCase()) {
      case 'pending': return 'Pending Confirmation';
      case 'confirmed': return 'Confirmed';
      case 'completed': return 'Completed';
      case 'canceled': return 'Canceled';
      default: return status;
    }
  };

  const formatDateTime = (dateString) => {
    try {
      const date = new Date(dateString);
      return format(date, 'MMM d, yyyy h:mm a');
    } catch (error) {
      return dateString;
    }
  };

  const formatDuration = (hours) => {
    if (hours < 1) {
      return `${Math.round(hours * 60)} minutes`;
    }
    return `${hours} hour${hours !== 1 ? 's' : ''}`;
  };

  const canConfirm = () => {
    return (
      booking.status === 'pending' &&
      user.id === booking.guide.user_id
    );
  };

  const canCancel = () => {
    return (
      booking.status === 'pending' ||
      booking.status === 'confirmed'
    ) && user.id === booking.user_id;
  };

  const isGuide = () => {
    return user.id === booking.guide.user_id;
  };

  return (
    <View style={styles.container}>
      <ScrollView
        style={styles.content}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        {/* Booking Header */}
        <View style={styles.header}>
          <View style={styles.guideInfo}>
            <Text style={styles.guideName}>{booking.guide.name}</Text>
            <Text style={styles.bookingId}>Booking #{booking.id}</Text>
          </View>
          
          <View style={[styles.statusBadge, { backgroundColor: `${getStatusColor(booking.status)}20` }]}>
            <Text style={[styles.statusText, { color: getStatusColor(booking.status) }]}>
              {getStatusText(booking.status)}
            </Text>
          </View>
        </View>

        {/* Booking Details */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Booking Details</Text>
          
          <View style={styles.detailRow}>
            <Ionicons name="calendar" size={20} color="#666" />
            <View style={styles.detailContent}>
              <Text style={styles.detailLabel}>Date & Time</Text>
              <Text style={styles.detailValue}>
                {formatDateTime(booking.start_time)} - {formatDateTime(booking.end_time)}
              </Text>
            </View>
          </View>

          <View style={styles.detailRow}>
            <Ionicons name="time" size={20} color="#666" />
            <View style={styles.detailContent}>
              <Text style={styles.detailLabel}>Duration</Text>
              <Text style={styles.detailValue}>{formatDuration(booking.duration_hours)}</Text>
            </View>
          </View>

          {booking.meeting_point && (
            <View style={styles.detailRow}>
              <Ionicons name="location" size={20} color="#666" />
              <View style={styles.detailContent}>
                <Text style={styles.detailLabel}>Meeting Point</Text>
                <Text style={styles.detailValue}>{booking.meeting_point}</Text>
              </View>
            </View>
          )}

          <View style={styles.detailRow}>
            <Ionicons name="cash" size={20} color="#666" />
            <View style={styles.detailContent}>
              <Text style={styles.detailLabel}>Total Amount</Text>
              <Text style={styles.amount}>₹{booking.amount} {booking.currency}</Text>
            </View>
          </View>

          {booking.notes && (
            <View style={styles.detailRow}>
              <Ionicons name="document-text" size={20} color="#666" />
              <View style={styles.detailContent}>
                <Text style={styles.detailLabel}>Notes</Text>
                <Text style={styles.detailValue}>{booking.notes}</Text>
              </View>
            </View>
          )}
        </View>

        {/* Action Buttons */}
        <View style={styles.actionsContainer}>
          {canConfirm() && (
            <TouchableOpacity
              style={[styles.actionButton, styles.confirmButton]}
              onPress={handleConfirmBooking}
              disabled={loading}
            >
              {loading ? (
                <ActivityIndicator color="#FFFFFF" size="small" />
              ) : (
                <Text style={styles.actionButtonText}>Confirm Booking</Text>
              )}
            </TouchableOpacity>
          )}

          {canCancel() && (
            <TouchableOpacity
              style={[styles.actionButton, styles.cancelButton]}
              onPress={handleCancelBooking}
              disabled={loading}
            >
              {loading ? (
                <ActivityIndicator color="#FFFFFF" size="small" />
              ) : (
                <Text style={styles.actionButtonText}>Cancel Booking</Text>
              )}
            </TouchableOpacity>
          )}

          {booking.status === 'confirmed' && isGuide() && (
            <TouchableOpacity
              style={[styles.actionButton, styles.completeButton]}
              onPress={() => Alert.alert('Complete Booking', 'Mark this booking as completed?')}
            >
              <Text style={styles.actionButtonText}>Complete Booking</Text>
            </TouchableOpacity>
          )}
        </View>

        {/* Messages Section */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Messages</Text>
          
          {messages.length === 0 ? (
            <View style={styles.emptyMessages}>
              <Ionicons name="chatbubbles-outline" size={48} color="#DDD" />
              <Text style={styles.emptyMessagesText}>No messages yet</Text>
              <Text style={styles.emptyMessagesSubtext}>Start a conversation with your guide</Text>
            </View>
          ) : (
            <View style={styles.messagesContainer}>
              {messages.map((message, index) => (
                <MessageBubble
                  key={message.id}
                  message={message}
                  isOwnMessage={message.sender_id === user.id}
                  showAvatar={index === 0 || messages[index - 1]?.sender_id !== message.sender_id}
                />
              ))}
            </View>
          )}
        </View>
      </ScrollView>

      {/* Message Input */}
      {(booking.status === 'pending' || booking.status === 'confirmed') && (
        <View style={styles.messageInputContainer}>
          <TextInput
            style={styles.messageInput}
            placeholder="Type a message..."
            value={newMessage}
            onChangeText={setNewMessage}
            multiline
          />
          <TouchableOpacity
            style={styles.sendButton}
            onPress={handleSendMessage}
            disabled={sendingMessage || !newMessage.trim()}
          >
            {sendingMessage ? (
              <ActivityIndicator color="#D4AF37" size="small" />
            ) : (
              <Ionicons name="send" size={20} color="#D4AF37" />
            )}
          </TouchableOpacity>
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F8F8F8',
  },
  content: {
    flex: 1,
  },
  header: {
    backgroundColor: '#FFFFFF',
    padding: 20,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    borderBottomWidth: 1,
    borderBottomColor: '#EEE',
  },
  guideInfo: {
    flex: 1,
  },
  guideName: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 4,
  },
  bookingId: {
    fontSize: 14,
    color: '#999',
  },
  statusBadge: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
  },
  statusText: {
    fontSize: 14,
    fontWeight: '600',
  },
  section: {
    backgroundColor: '#FFFFFF',
    marginVertical: 8,
    padding: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 16,
  },
  detailRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    marginBottom: 16,
  },
  detailContent: {
    flex: 1,
    marginLeft: 12,
  },
  detailLabel: {
    fontSize: 12,
    color: '#999',
    marginBottom: 2,
  },
  detailValue: {
    fontSize: 16,
    color: '#333',
  },
  amount: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#D4AF37',
  },
  actionsContainer: {
    padding: 20,
  },
  actionButton: {
    paddingVertical: 16,
    borderRadius: 8,
    alignItems: 'center',
    marginBottom: 12,
  },
  confirmButton: {
    backgroundColor: '#4CAF50',
  },
  cancelButton: {
    backgroundColor: '#F44336',
  },
  completeButton: {
    backgroundColor: '#2196F3',
  },
  actionButtonText: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#FFFFFF',
  },
  emptyMessages: {
    alignItems: 'center',
    paddingVertical: 32,
  },
  emptyMessagesText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#666',
    marginTop: 16,
  },
  emptyMessagesSubtext: {
    fontSize: 14,
    color: '#999',
    marginTop: 4,
  },
  messagesContainer: {
    marginBottom: 16,
  },
  messageInputContainer: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    backgroundColor: '#FFFFFF',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderTopWidth: 1,
    borderTopColor: '#EEE',
  },
  messageInput: {
    flex: 1,
    borderWidth: 1,
    borderColor: '#DDD',
    borderRadius: 20,
    paddingHorizontal: 16,
    paddingVertical: 12,
    fontSize: 16,
    maxHeight: 100,
    marginRight: 8,
  },
  sendButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#F0F0F0',
    justifyContent: 'center',
    alignItems: 'center',
  },
});

export default BookingDetailScreen;