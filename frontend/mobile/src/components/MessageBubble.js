// frontend/mobile/src/components/MessageBubble.js
import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { format } from 'date-fns';

const MessageBubble = ({ message, isOwnMessage, showAvatar = false }) => {
  const formatTime = (dateString) => {
    try {
      const date = new Date(dateString);
      return format(date, 'h:mm a');
    } catch (error) {
      return '';
    }
  };

  const renderContent = () => {
    switch (message.message_type) {
      case 'image':
        return (
          <View style={styles.imageContainer}>
            <Text style={styles.imagePlaceholder}>📷 Image</Text>
          </View>
        );
      case 'location':
        return (
          <View style={styles.locationContainer}>
            <Text style={styles.locationText}>📍 Location</Text>
          </View>
        );
      default:
        return (
          <Text style={[styles.messageText, isOwnMessage && styles.ownMessageText]}>
            {message.content}
          </Text>
        );
    }
  };

  return (
    <View style={[styles.container, isOwnMessage ? styles.ownContainer : styles.otherContainer]}>
      {!isOwnMessage && showAvatar && (
        <View style={styles.avatar}>
          <Text style={styles.avatarText}>
            {message.sender?.username?.charAt(0)?.toUpperCase() || 'U'}
          </Text>
        </View>
      )}
      
      <View style={[styles.bubble, isOwnMessage ? styles.ownBubble : styles.otherBubble]}>
        {renderContent()}
        <Text style={[styles.timeText, isOwnMessage && styles.ownTimeText]}>
          {formatTime(message.created_at)}
        </Text>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    marginVertical: 4,
    marginHorizontal: 16,
  },
  ownContainer: {
    justifyContent: 'flex-end',
  },
  otherContainer: {
    justifyContent: 'flex-start',
  },
  avatar: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: '#E0E0E0',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 8,
  },
  avatarText: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#666',
  },
  bubble: {
    maxWidth: '80%',
    padding: 12,
    borderRadius: 18,
  },
  ownBubble: {
    backgroundColor: '#D4AF37',
    borderBottomRightRadius: 4,
  },
  otherBubble: {
    backgroundColor: '#F0F0F0',
    borderBottomLeftRadius: 4,
  },
  messageText: {
    fontSize: 16,
    color: '#333',
    lineHeight: 22,
  },
  ownMessageText: {
    color: '#FFFFFF',
  },
  imageContainer: {
    alignItems: 'center',
  },
  imagePlaceholder: {
    fontSize: 14,
    color: '#666',
  },
  locationContainer: {
    alignItems: 'center',
  },
  locationText: {
    fontSize: 14,
    color: '#1976D2',
    fontWeight: '600',
  },
  timeText: {
    fontSize: 11,
    color: '#999',
    marginTop: 4,
    textAlign: 'right',
  },
  ownTimeText: {
    color: '#FFFFFFCC',
  },
});

export default MessageBubble;