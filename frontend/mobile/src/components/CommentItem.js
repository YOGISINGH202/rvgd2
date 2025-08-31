import React from 'react';
import {
  View,
  Text,
  Image,
  StyleSheet,
  TouchableOpacity
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { format } from 'date-fns';

const CommentItem = ({ 
  comment, 
  currentUser, 
  onUserPress 
}) => {
  const formatDate = (dateString) => {
    try {
      const date = new Date(dateString);
      return format(date, 'MMM d, h:mm a');
    } catch (error) {
      return dateString;
    }
  };

  return (
    <View style={styles.container}>
      <TouchableOpacity 
        style={styles.userContainer}
        onPress={() => onUserPress && onUserPress(comment.user_id)}
      >
        {comment.user_avatar ? (
          <Image source={{ uri: comment.user_avatar }} style={styles.avatar} />
        ) : (
          <View style={styles.avatarPlaceholder}>
            <Ionicons name="person" size={16} color="#666" />
          </View>
        )}
      </TouchableOpacity>

      <View style={styles.contentContainer}>
        <View style={styles.commentHeader}>
          <TouchableOpacity onPress={() => onUserPress && onUserPress(comment.user_id)}>
            <Text style={styles.userName}>
              {comment.user_name || `User ${comment.user_id}`}
            </Text>
          </TouchableOpacity>
          <Text style={styles.commentTime}>
            {formatDate(comment.created_at)}
          </Text>
        </View>
        <Text style={styles.commentText}>{comment.content}</Text>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    padding: 16,
    backgroundColor: '#FFFFFF',
    borderBottomWidth: 1,
    borderBottomColor: '#F0F0F0',
  },
  userContainer: {
    marginRight: 12,
  },
  avatar: {
    width: 32,
    height: 32,
    borderRadius: 16,
  },
  avatarPlaceholder: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: '#F0F0F0',
    justifyContent: 'center',
    alignItems: 'center',
  },
  contentContainer: {
    flex: 1,
  },
  commentHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  userName: {
    fontSize: 14,
    fontWeight: '600',
    color: '#333',
    marginRight: 8,
  },
  commentTime: {
    fontSize: 12,
    color: '#888',
  },
  commentText: {
    fontSize: 14,
    lineHeight: 20,
    color: '#444',
  },
});

export default CommentItem;