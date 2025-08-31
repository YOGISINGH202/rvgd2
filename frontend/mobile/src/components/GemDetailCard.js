// frontend/mobile/src/components/GemDetailCard.js
import React from 'react';
import {
  View,
  Text,
  Image,
  StyleSheet,
  TouchableOpacity
} from 'react-native';

const GemDetailCard = ({ gem, onPress }) => {
  return (
    <TouchableOpacity style={styles.card} onPress={() => onPress(gem)}>
      <Text style={styles.title}>{gem.title}</Text>
      <Text style={styles.distance}>📍 {gem.distance_km ? `${gem.distance_km.toFixed(1)} km away` : 'Location unknown'}</Text>
      
      {gem.image_url ? (
        <Image 
          source={{ uri: gem.image_url }} 
          style={styles.image} 
          resizeMode="cover"
        />
      ) : (
        <View style={styles.placeholderImage}>
          <Text style={styles.placeholderText}>No Image</Text>
        </View>
      )}
      
      <View style={styles.statsContainer}>
        <View style={styles.statItem}>
          <Text style={styles.statNumber}>{gem.votes}</Text>
          <Text style={styles.statLabel}>Votes</Text>
        </View>
        <View style={styles.statItem}>
          <Text style={styles.statNumber}>{gem.posts_count || 0}</Text>
          <Text style={styles.statLabel}>Posts</Text>
        </View>
      </View>
      
      <TouchableOpacity style={styles.seePostsButton}>
        <Text style={styles.seePostsText}>See Posts →</Text>
      </TouchableOpacity>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#FFF8E1',
    borderRadius: 16,
    padding: 16,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
    elevation: 5,
    borderWidth: 1,
    borderColor: '#FFD700',
  },
  title: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#800000',
    marginBottom: 4,
  },
  distance: {
    fontSize: 12,
    color: '#666',
    marginBottom: 12,
  },
  image: {
    width: '100%',
    height: 150,
    borderRadius: 12,
    marginBottom: 12,
  },
  placeholderImage: {
    width: '100%',
    height: 150,
    backgroundColor: '#f0f0f0',
    borderRadius: 12,
    marginBottom: 12,
    justifyContent: 'center',
    alignItems: 'center',
  },
  placeholderText: {
    color: '#999',
    fontSize: 16,
  },
  statsContainer: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginBottom: 16,
    paddingVertical: 8,
    borderTopWidth: 1,
    borderBottomWidth: 1,
    borderColor: '#D4AF37',
  },
  statItem: {
    alignItems: 'center',
  },
  statNumber: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#800000',
  },
  statLabel: {
    fontSize: 12,
    color: '#666',
  },
  seePostsButton: {
    backgroundColor: '#D4AF37',
    paddingVertical: 12,
    borderRadius: 12,
    alignItems: 'center',
  },
  seePostsText: {
    color: '#FFFFFF',
    fontWeight: 'bold',
    fontSize: 16,
  },
});

export default GemDetailCard;
