// frontend/mobile/src/components/GuideCard.js
import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Image } from 'react-native';
import Ionicons from 'react-native-vector-icons/Ionicons';

const GuideCard = ({ guide, onPress }) => {
  const renderRating = (rating) => {
    const stars = [];
    const fullStars = Math.floor(rating);
    const hasHalfStar = rating % 1 !== 0;
    
    for (let i = 0; i < fullStars; i++) {
      stars.push(<Ionicons key={`full-${i}`} name="star" size={16} color="#FFD700" />);
    }
    
    if (hasHalfStar) {
      stars.push(<Ionicons key="half" name="star-half" size={16} color="#FFD700" />);
    }
    
    const emptyStars = 5 - Math.ceil(rating);
    for (let i = 0; i < emptyStars; i++) {
      stars.push(<Ionicons key={`empty-${i}`} name="star-outline" size={16} color="#FFD700" />);
    }
    
    return <View style={styles.starsContainer}>{stars}</View>;
  };

  return (
    <TouchableOpacity style={styles.card} onPress={() => onPress && onPress(guide)}>
      <View style={styles.cardContent}>
        {guide.profile_image_url ? (
          <Image source={{ uri: guide.profile_image_url }} style={styles.avatar} />
        ) : (
          <View style={styles.avatarPlaceholder}>
            <Ionicons name="person" size={24} color="#888" />
          </View>
        )}
        
        <View style={styles.infoContainer}>
          <Text style={styles.name}>{guide.name}</Text>
          
          {guide.bio ? (
            <Text style={styles.bio} numberOfLines={2}>
              {guide.bio}
            </Text>
          ) : null}
          
          <View style={styles.statsContainer}>
            {renderRating(guide.rating)}
            <Text style={styles.statText}>
              ({guide.total_bookings} bookings)
            </Text>
          </View>
          
          {guide.languages ? (
            <View style={styles.languagesContainer}>
              <Ionicons name="language" size={14} color="#666" />
              <Text style={styles.languagesText}>{guide.languages}</Text>
            </View>
          ) : null}
          
          {guide.hourly_rate ? (
            <Text style={styles.rate}>₹{guide.hourly_rate}/hour</Text>
          ) : null}
        </View>
      </View>
      
      {guide.is_verified && (
        <View style={styles.verifiedBadge}>
          <Ionicons name="checkmark-circle" size={16} color="#4CAF50" />
          <Text style={styles.verifiedText}>Verified</Text>
        </View>
      )}
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    marginHorizontal: 16,
    marginVertical: 8,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
    elevation: 5,
    position: 'relative',
  },
  cardContent: {
    flexDirection: 'row',
    alignItems: 'flex-start',
  },
  avatar: {
    width: 60,
    height: 60,
    borderRadius: 30,
    marginRight: 12,
  },
  avatarPlaceholder: {
    width: 60,
    height: 60,
    borderRadius: 30,
    backgroundColor: '#F5F5F5',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  infoContainer: {
    flex: 1,
  },
  name: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 4,
  },
  bio: {
    fontSize: 14,
    color: '#666',
    marginBottom: 8,
    lineHeight: 20,
  },
  statsContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  starsContainer: {
    flexDirection: 'row',
    marginRight: 8,
  },
  statText: {
    fontSize: 12,
    color: '#666',
  },
  languagesContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  languagesText: {
    fontSize: 12,
    color: '#666',
    marginLeft: 4,
  },
  rate: {
    fontSize: 14,
    fontWeight: '600',
    color: '#D4AF37',
  },
  verifiedBadge: {
    position: 'absolute',
    top: 12,
    right: 12,
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#E8F5E9',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
  },
  verifiedText: {
    fontSize: 12,
    color: '#4CAF50',
    fontWeight: '600',
    marginLeft: 4,
  },
});

export default GuideCard;