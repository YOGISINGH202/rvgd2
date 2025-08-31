// mobile/src/screens/SocialFeedScreen.js
import React, { useEffect, useState } from 'react';
import {
  View,
  FlatList,
  Text,
  StyleSheet,
  Image,
  TouchableOpacity,
  RefreshControl,
  Alert
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';

const SocialFeedScreen = () => {
  const [posts, setPosts] = useState([]);
  const [refreshing, setRefreshing] = useState(false);

  const fetchPosts = async () => {
    try {
      const res = await fetch('http://localhost:8000/social/posts');
      const data = await res.json();
      setPosts(data);
    } catch (err) {
      console.error(err);
      Alert.alert("Error", "Could not load posts");
    }
  };

  useEffect(() => {
    fetchPosts();
  }, []);

  const handleLike = async (postId) => {
    try {
      const res = await fetch(`http://localhost:8000/social/posts/${postId}/like`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_id: 1 }) // Replace with real user ID
      });

      if (res.ok) {
        setPosts(prev =>
          prev.map(p =>
            p.id === postId ? { ...p, likes_count: p.likes_count + 1 } : p
          )
        );
      } else {
        throw new Error(await res.text());
      }
    } catch (err) {
      console.error(err);
      Alert.alert("Error", "Could not like post");
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    fetchPosts().then(() => setRefreshing(false));
  };

  const renderPost = ({ item }) => (
    <View style={styles.card}>
      <View style={styles.header}>
        <Text style={styles.username}>User {item.user_id}</Text>
        <Text style={styles.time}>{new Date(item.created_at).toLocaleDateString()}</Text>
      </View>

      {item.content && <Text style={styles.content}>{item.content}</Text>}

      {item.image_url && (
        <Image
          source={{ uri: `http://localhost:8000${item.image_url}` }}
          style={styles.image}
        />
      )}

      <View style={styles.footer}>
        <Text style={styles.stats}>
          ❤️ {item.likes_count} • 💬 {item.comments_count}
        </Text>
        <TouchableOpacity style={styles.likeButton} onPress={() => handleLike(item.id)}>
          <Text style={styles.likeText}>👍 Like</Text>
        </TouchableOpacity>
      </View>
    </View>
  );

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Social Feed</Text>
      <FlatList
        data={posts}
        renderItem={renderPost}
        keyExtractor={item => item.id.toString()}
        showsVerticalScrollIndicator={false}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
    padding: 16,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    textAlign: 'center',
    marginVertical: 16,
    color: '#800000',
  },
  card: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 8,
  },
  username: {
    fontWeight: 'bold',
    color: '#1E3A8A',
  },
  time: {
    fontSize: 12,
    color: '#666',
  },
  content: {
    fontSize: 16,
    lineHeight: 22,
    marginBottom: 12,
    color: '#333',
  },
  image: {
    width: '100%',
    height: 200,
    borderRadius: 8,
    marginBottom: 12,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  stats: {
    fontSize: 14,
    color: '#50C878',
  },
  likeButton: {
    backgroundColor: '#D4AF37',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 8,
  },
  likeText: {
    color: '#FFFFFF',
    fontWeight: 'bold',
  },
});

export default SocialFeedScreen;