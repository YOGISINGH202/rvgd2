// frontend/mobile/src/components/PostCard.js
import React, { useState } from 'react';
import {
  View,
  Text,
  Image,
  TouchableOpacity,
  StyleSheet,
  Alert
} from 'react-native';
import Icon from 'react-native-vector-icons/Ionicons';
import socialService from '../services/socialService';

const PostCard = ({ post, userId, onPostUpdated }) => {
  const [isLiked, setIsLiked] = useState(false);
  const [likesCount, setLikesCount] = useState(post.likes_count || 0);
  const [commentsCount, setCommentsCount] = useState(post.comments_count || 0);

  const handleLike = async () => {
    try {
      if (isLiked) {
        await socialService.unlikePost(post.id, userId);
        setLikesCount(prev => prev - 1);
      } else {
        await socialService.likePost(post.id, userId);
        setLikesCount(prev => prev + 1);
      }
      setIsLiked(!isLiked);
      
      if (onPostUpdated) {
        onPostUpdated();
      }
    } catch (error) {
      console.error('Error liking post:', error);
      Alert.alert('Error', 'Failed to like post');
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInHours = Math.floor((now - date) / (1000 * 60 * 60));
    
    if (diffInHours < 1) {
      return 'Just now';
    } else if (diffInHours < 24) {
      return `${diffInHours}h ago`;
    } else {
      return date.toLocaleDateString();
    }
  };

  return (
    <View style={styles.card}>
      {/* Post Header */}
      <View style={styles.header}>
        <View style={styles.userAvatar}>
          <Icon name="person-circle" size={40} color="#800000" />
        </View>
        <View style={styles.userInfo}>
          <Text style={styles.userName}>Traveler {post.user_id}</Text>
          <Text style={styles.postTime}>{formatDate(post.created_at)}</Text>
        </View>
      </View>

      {/* Post Content */}
      <View style={styles.content}>
        <Text style={styles.postText}>{post.content}</Text>
        
        {post.image_url && (
          <Image 
            source={{ uri: post.image_url.startsWith('http') ? post.image_url : `http://localhost:8000${post.image_url}` }} 
            style={styles.postImage}
            resizeMode="cover"
          />
        )}
      </View>

      {/* Post Stats */}
      <View style={styles.stats}>
        <Text style={styles.statsText}>
          {likesCount} {likesCount === 1 ? 'like' : 'likes'} • {commentsCount} {commentsCount === 1 ? 'comment' : 'comments'}
        </Text>
      </View>

      {/* Action Buttons */}
      <View style={styles.actions}>
        <TouchableOpacity 
          style={[styles.actionButton, isLiked && styles.likedButton]}
          onPress={handleLike}
        >
          <Icon 
            name={isLiked ? "heart" : "heart-outline"} 
            size={20} 
            color={isLiked ? "#ff4444" : "#666666"} 
          />
          <Text style={[styles.actionText, isLiked && styles.likedText]}>
            Like
          </Text>
        </TouchableOpacity>

        <TouchableOpacity style={styles.actionButton}>
          <Icon name="chatbubble-outline" size={20} color="#666666" />
          <Text style={styles.actionText}>Comment</Text>
        </TouchableOpacity>

        <TouchableOpacity style={styles.actionButton}>
          <Icon name="share-outline" size={20} color="#666666" />
          <Text style={styles.actionText}>Share</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#FFFFFF',
    marginVertical: 8,
    marginHorizontal: 16,
    borderRadius: 12,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
    elevation: 5,
  },
  header: {
    flexDirection: 'row',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#EEEEEE',
  },
  userAvatar: {
    marginRight: 12,
  },
  userInfo: {
    justifyContent: 'center',
  },
  userName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#800000',
  },
  postTime: {
    fontSize: 12,
    color: '#666666',
    marginTop: 2,
  },
  content: {
    padding: 16,
  },
  postText: {
    fontSize: 16,
    lineHeight: 22,
    color: '#333333',
    marginBottom: 12,
  },
  postImage: {
    width: '100%',
    height: 200,
    borderRadius: 8,
  },
  stats: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderTopWidth: 1,
    borderTopColor: '#EEEEEE',
  },
  statsText: {
    fontSize: 14,
    color: '#666666',
  },
  actions: {
    flexDirection: 'row',
    borderTopWidth: 1,
    borderTopColor: '#EEEEEE',
  },
  actionButton: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 12,
  },
  likedButton: {
    backgroundColor: 'rgba(255, 68, 68, 0.1)',
  },
  actionText: {
    marginLeft: 8,
    fontSize: 14,
    color: '#666666',
    fontWeight: '500',
  },
  likedText: {
    color: '#ff4444',
  },
});

export default PostCard;
