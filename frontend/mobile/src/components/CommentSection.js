// mobile/src/components/CommentSection.js
import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TextInput,
  TouchableOpacity,
  FlatList,
  Image,
  Alert
} from 'react-native';
import axios from '../services/apiClient';
import { useAuth } from '../context/AuthContext';
import { formatDistanceToNow } from 'date-fns';

const CommentSection = ({ postId, comments = [], onCommentsUpdate }) => {
  const { user } = useAuth();
  const [newComment, setNewComment] = useState('');
  const [replyingTo, setReplyingTo] = useState(null);
  const [replyText, setReplyText] = useState('');

  const handleAddComment = async () => {
    if (!newComment.trim()) {
      Alert.alert('Error', 'Please enter a comment');
      return;
    }

    try {
      await axios.post('/posts/comments', {
        content: newComment,
        post_id: postId,
        author_id: user.id
      });
      
      setNewComment('');
      onCommentsUpdate && onCommentsUpdate();
    } catch (error) {
      console.error('Error adding comment:', error);
      Alert.alert('Error', 'Failed to add comment');
    }
  };

  const handleAddReply = async (parentId) => {
    if (!replyText.trim()) {
      Alert.alert('Error', 'Please enter a reply');
      return;
    }

    try {
      await axios.post('/posts/comments', {
        content: replyText,
        post_id: postId,
        parent_id: parentId,
        author_id: user.id
      });
      
      setReplyingTo(null);
      setReplyText('');
      onCommentsUpdate && onCommentsUpdate();
    } catch (error) {
      console.error('Error adding reply:', error);
      Alert.alert('Error', 'Failed to add reply');
    }
  };

  const handleLikeComment = async (commentId, isLiked) => {
    try {
      if (isLiked) {
        await axios.delete('/posts/vote', {
          params: { comment_id: commentId, user_id: user.id }
        });
      } else {
        await axios.post('/posts/vote', {
          comment_id: commentId,
          vote_type: 1,
          user_id: user.id
        });
      }
      onCommentsUpdate && onCommentsUpdate();
    } catch (error) {
      console.error('Error liking comment:', error);
      Alert.alert('Error', 'Failed to like comment');
    }
  };

  const renderComment = ({ item: comment }) => {
    const isLiked = comment.likes_count > 0;
    const timeAgo = formatDistanceToNow(new Date(comment.created_at), { addSuffix: true });

    return (
      <View style={styles.commentContainer}>
        <View style={styles.commentHeader}>
          <Image 
            source={{ uri: comment.author.avatar_url || 'https://via.placeholder.com/30' }} 
            style={styles.commentAvatar}
          />
          <View style={styles.commentInfo}>
            <View style={styles.commentAuthorRow}>
              <Text style={styles.commentAuthor}>{comment.author.name}</Text>
              {comment.author.is_verified && (
                <Text style={styles.verifiedBadge}>✓</Text>
              )}
            </View>
            <Text style={styles.commentTime}>{timeAgo}</Text>
          </View>
        </View>

        <Text style={styles.commentText}>{comment.content}</Text>

        <View style={styles.commentActions}>
          <TouchableOpacity 
            style={styles.actionButton}
            onPress={() => handleLikeComment(comment.id, isLiked)}
          >
            <Text style={[styles.actionText, isLiked && styles.likedText]}>
              👍 {comment.likes_count}
            </Text>
          </TouchableOpacity>
          
          <TouchableOpacity 
            style={styles.actionButton}
            onPress={() => setReplyingTo(comment.id)}
          >
            <Text style={styles.actionText}>↩️ Reply</Text>
          </TouchableOpacity>
        </View>

        {/* Replies */}
        {comment.replies && comment.replies.length > 0 && (
          <View style={styles.repliesContainer}>
            {comment.replies.map(reply => (
              <View key={reply.id} style={styles.replyContainer}>
                <View style={styles.replyHeader}>
                  <Image 
                    source={{ uri: reply.author.avatar_url || 'https://via.placeholder.com/25' }} 
                    style={styles.replyAvatar}
                  />
                  <View style={styles.replyInfo}>
                    <Text style={styles.replyAuthor}>{reply.author.name}</Text>
                    <Text style={styles.replyTime}>
                      {formatDistanceToNow(new Date(reply.created_at), { addSuffix: true })}
                    </Text>
                  </View>
                </View>
                <Text style={styles.replyText}>{reply.content}</Text>
              </View>
            ))}
          </View>
        )}

        {/* Reply input */}
        {replyingTo === comment.id && (
          <View style={styles.replyInputContainer}>
            <TextInput
              style={styles.replyInput}
              placeholder="Write a reply..."
              value={replyText}
              onChangeText={setReplyText}
              multiline
            />
            <View style={styles.replyActions}>
              <TouchableOpacity 
                style={styles.cancelButton}
                onPress={() => setReplyingTo(null)}
              >
                <Text style={styles.cancelButtonText}>Cancel</Text>
              </TouchableOpacity>
              <TouchableOpacity 
                style={styles.sendButton}
                onPress={() => handleAddReply(comment.id)}
              >
                <Text style={styles.sendButtonText}>Send</Text>
              </TouchableOpacity>
            </View>
          </View>
        )}
      </View>
    );
  };

  return (
    <View style={styles.container}>
      <Text style={styles.sectionTitle}>Comments ({comments.length})</Text>
      
      {/* Add comment */}
      <View style={styles.addCommentContainer}>
        <Image 
          source={{ uri: user?.avatar_url || 'https://via.placeholder.com/30' }} 
          style={styles.userAvatar}
        />
        <View style={styles.commentInputContainer}>
          <TextInput
            style={styles.commentInput}
            placeholder="Add a comment..."
            value={newComment}
            onChangeText={setNewComment}
            multiline
          />
          <TouchableOpacity 
            style={styles.sendCommentButton}
            onPress={handleAddComment}
            disabled={!newComment.trim()}
          >
            <Text style={styles.sendCommentText}>Post</Text>
          </TouchableOpacity>
        </View>
      </View>

      {/* Comments list */}
      <FlatList
        data={comments}
        keyExtractor={(item) => item.id.toString()}
        renderItem={renderComment}
        ListEmptyComponent={
          <Text style={styles.noCommentsText}>No comments yet. Be the first to comment!</Text>
        }
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    padding: 16,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 16,
  },
  addCommentContainer: {
    flexDirection: 'row',
    marginBottom: 16,
  },
  userAvatar: {
    width: 30,
    height: 30,
    borderRadius: 15,
    marginRight: 12,
  },
  commentInputContainer: {
    flex: 1,
    flexDirection: 'row',
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 20,
    paddingHorizontal: 12,
    alignItems: 'center',
  },
  commentInput: {
    flex: 1,
    paddingVertical: 8,
    fontSize: 14,
  },
  sendCommentButton: {
    paddingHorizontal: 12,
    paddingVertical: 8,
  },
  sendCommentText: {
    color: '#8B0000',
    fontWeight: 'bold',
  },
  commentContainer: {
    marginBottom: 16,
    padding: 12,
    backgroundColor: '#f9f9f9',
    borderRadius: 8,
  },
  commentHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 8,
  },
  commentAvatar: {
    width: 30,
    height: 30,
    borderRadius: 15,
    marginRight: 8,
  },
  commentInfo: {
    flex: 1,
  },
  commentAuthorRow: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  commentAuthor: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#333',
  },
  verifiedBadge: {
    backgroundColor: '#4CAF50',
    color: '#fff',
    fontSize: 10,
    paddingHorizontal: 3,
    borderRadius: 6,
    marginLeft: 4,
  },
  commentTime: {
    fontSize: 12,
    color: '#666',
  },
  commentText: {
    fontSize: 14,
    color: '#444',
    lineHeight: 18,
    marginBottom: 8,
  },
  commentActions: {
    flexDirection: 'row',
  },
  actionButton: {
    marginRight: 16,
  },
  actionText: {
    fontSize: 12,
    color: '#666',
  },
  likedText: {
    color: '#8B0000',
    fontWeight: 'bold',
  },
  repliesContainer: {
    marginTop: 12,
    borderLeftWidth: 2,
    borderLeftColor: '#ddd',
    paddingLeft: 12,
  },
  replyContainer: {
    marginBottom: 12,
  },
  replyHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  replyAvatar: {
    width: 25,
    height: 25,
    borderRadius: 12.5,
    marginRight: 8,
  },
  replyInfo: {
    flex: 1,
  },
  replyAuthor: {
    fontSize: 13,
    fontWeight: 'bold',
    color: '#333',
  },
  replyTime: {
    fontSize: 11,
    color: '#666',
  },
  replyText: {
    fontSize: 13,
    color: '#555',
    lineHeight: 16,
  },
  replyInputContainer: {
    marginTop: 12,
    padding: 12,
    backgroundColor: '#fff',
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#ddd',
  },
  replyInput: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 8,
    fontSize: 14,
    marginBottom: 8,
    minHeight: 40,
  },
  replyActions: {
    flexDirection: 'row',
    justifyContent: 'flex-end',
  },
  cancelButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    marginRight: 8,
  },
  cancelButtonText: {
    color: '#666',
  },
  sendButton: {
    backgroundColor: '#8B0000',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 8,
  },
  sendButtonText: {
    color: '#fff',
    fontWeight: 'bold',
  },
  noCommentsText: {
    textAlign: 'center',
    color: '#666',
    fontStyle: 'italic',
    padding: 20,
  },
});

export default CommentSection;