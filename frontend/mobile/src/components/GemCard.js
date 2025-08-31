// frontend/mobile/src/components/GemCard.js
import React from 'react';
import {
  View,
  Text,
  Image,
  StyleSheet,
  TouchableOpacity,
  Alert
} from 'react-native';
import { useAuth } from '../context/AuthContext';

const GemCard = ({ gem, onVote, onViewDetails }) => {
  const { user } = useAuth();

  const handleVote = () => {
    if (!user) {
      Alert.alert("Login Required", "Please login to vote for gems");
      return;
    }
    onVote(gem.id);
  };

  return (
    <View style={styles.card}>
      <TouchableOpacity onPress={() => onViewDetails && onViewDetails(gem)}>
        <Text style={styles.title}>{gem.title}</Text>
        <Text style={styles.user}>Submitted by: {gem.user_name || 'Anonymous'}</Text>
        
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
        
        <Text style={styles.description} numberOfLines={3}>
          {gem.description}
        </Text>
      </TouchableOpacity>

      <View style={styles.footer}>
        <View style={styles.voteSection}>
          <Text style={styles.voteCount}>❤️ {gem.votes} votes</Text>
        </View>
        
        <TouchableOpacity style={styles.voteButton} onPress={handleVote}>
          <Text style={styles.voteText}>👍 Vote</Text>
        </TouchableOpacity>
      </View>
    </View>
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
  user: {
    fontSize: 12,
    color: '#666',
    marginBottom: 12,
  },
  image: {
    width: '100%',
    height: 180,
    borderRadius: 12,
    marginBottom: 12,
  },
  placeholderImage: {
    width: '100%',
    height: 180,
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
  description: {
    fontSize: 14,
    lineHeight: 20,
    color: '#1E3A8A',
    marginBottom: 16,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    borderTopWidth: 1,
    borderTopColor: '#D4AF37',
    paddingTop: 12,
  },
  voteSection: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  voteCount: {
    fontSize: 14,
    fontWeight: '600',
    color: '#50C878',
  },
  voteButton: {
    backgroundColor: '#D4AF37',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
  },
  voteText: {
    color: '#FFFFFF',
    fontWeight: 'bold',
    fontSize: 14,
  },
});

export default GemCard;
