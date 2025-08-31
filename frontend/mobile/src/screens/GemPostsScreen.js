// frontend/mobile/src/screens/GemPostsScreen.js
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  FlatList,
  StyleSheet,
  RefreshControl,
  Alert,
  TouchableOpacity,
  Platform
} from 'react-native';
import PostCard from '../components/PostCard';
import { useAuth } from '../context/AuthContext';

// Update the component to include create post functionality
const GemPostsScreen = ({ route, navigation }) => {
  const { gem } = route.params;
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const { user, location } = useAuth();

  // ... existing code ...

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity 
          style={styles.backButton}
          onPress={() => navigation.goBack()}
        >
          <Text style={styles.backButtonText}>← Back</Text>
        </TouchableOpacity>
        <Text style={styles.title} numberOfLines={1}>
          {gem.title}
        </Text>
        {user && (
          <TouchableOpacity 
            style={styles.createButton}
            onPress={() => navigation.navigate('CreatePost', { gem })}
          >
            <Text style={styles.createButtonText}>+</Text>
          </TouchableOpacity>
        )}
      </View>

      {/* ... rest of existing code ... */}

      {/* Update empty state to include create button */}
      <View style={styles.emptyContainer}>
        <Text style={styles.emptyText}>
          No posts yet for this gem. Be the first to share your experience!
        </Text>
        {user && (
          <TouchableOpacity 
            style={styles.createPostButton}
            onPress={() => navigation.navigate('CreatePost', { gem })}
          >
            <Text style={styles.createPostText}>Create First Post</Text>
          </TouchableOpacity>
        )}
      </View>
    </View>
  );
};

// Add these styles to the existing styles object
const additionalStyles = {
  createButton: {
    backgroundColor: '#D4AF37',
    width: 36,
    height: 36,
    borderRadius: 18,
    justifyContent: 'center',
    alignItems: 'center',
  },
  createButtonText: {
    color: '#FFFFFF',
    fontSize: 24,
    fontWeight: 'bold',
    lineHeight: 24,
  },
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    backgroundColor: '#800000',
  },
  backButton: {
    padding: 8,
  },
  backButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '600',
  },
  title: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#FFFFFF',
    flex: 1,
    textAlign: 'center',
    marginHorizontal: 16,
  },
  placeholder: {
    width: 60,
  },
  gemInfo: {
    backgroundColor: '#FFF8E1',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#D4AF37',
  },
  gemDescription: {
    fontSize: 14,
    lineHeight: 20,
    color: '#1E3A8A',
    marginBottom: 12,
  },
  gemStats: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  stat: {
    fontSize: 14,
    fontWeight: '600',
    color: '#800000',
  },
  listContent: {
    padding: 16,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingTop: 50,
  },
  emptyText: {
    fontSize: 16,
    color: '#666',
    textAlign: 'center',
    marginBottom: 20,
  },
  createPostButton: {
    backgroundColor: '#D4AF37',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 25,
  },
  createPostText: {
    color: '#FFFFFF',
    fontWeight: 'bold',
    fontSize: 16,
  },
});

export default GemPostsScreen;
