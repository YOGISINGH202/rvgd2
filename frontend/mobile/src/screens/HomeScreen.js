/**
 * Home Screen for Rajasthan Voice Tour Guide
 * Main landing screen with quick access to key features
 */

import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Image,
  Alert,
  SafeAreaView,
  StatusBar,
  Dimensions
} from 'react-native';

// Import context
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

// Import services
import { locationService } from '../services/locationService';

// Get screen dimensions
const { width } = Dimensions.get('window');

const HomeScreen = ({ navigation }) => {
  const { user } = useAuth();
  const { colors, isDarkMode } = useTheme();
  
  const [currentLocation, setCurrentLocation] = useState(null);
  const [loadingLocation, setLoadingLocation] = useState(false);
  
  // Get current location on mount
  useEffect(() => {
    getCurrentLocation();
  }, []);
  
  const getCurrentLocation = async () => {
    try {
      setLoadingLocation(true);
      const location = await locationService.getCurrentLocation();
      setCurrentLocation(location);
    } catch (error) {
      console.warn('Failed to get location:', error);
    } finally {
      setLoadingLocation(false);
    }
  };
  
  // Quick action buttons
  const quickActions = [
    {
      id: 'explore',
      title: 'Explore',
      icon: '🗺️',
      color: '#3B82F6',
      onPress: () => navigation.navigate('Explore')
    },
    {
      id: 'itinerary',
      title: 'Plan Trip',
      icon: '📅',
      color: '#10B981',
      onPress: () => navigation.navigate('ItineraryPlanner')
    },
    {
      id: 'ai',
      title: 'Ask AI',
      icon: '🤖',
      color: '#8B5CF6',
      onPress: () => navigation.navigate('AI') // Added AI navigation
    },
    {
      id: 'guides',
      title: 'Book Guide',
      icon: '👤',
      color: '#F59E0B',
      onPress: () => navigation.navigate('GuideBooking')
    }
  ];
  
  // Featured attractions
  const featuredAttractions = [
    {
      id: 1,
      name: 'Mehrangarh Fort',
      location: 'Jodhpur',
      image: require('../assets/images/mehrangarh.jpg'),
      rating: 4.8
    },
    {
      id: 2,
      name: 'Hawa Mahal',
      location: 'Jaipur',
      image: require('../assets/images/hawa-mahal.jpg'),
      rating: 4.6
    },
    {
      id: 3,
      name: 'Umaid Bhawan Palace',
      location: 'Jodhpur',
      image: require('../assets/images/umaid-bhawan.jpg'),
      rating: 4.9
    }
  ];
  
  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      <StatusBar 
        barStyle={isDarkMode ? 'light-content' : 'dark-content'} 
        backgroundColor={colors.primary} 
      />
      
      {/* Header */}
      <View style={[styles.header, { backgroundColor: colors.primary }]}>
        <View style={styles.headerContent}>
          <View>
            <Text style={styles.welcomeText}>Welcome,</Text>
            <Text style={styles.userName}>{user?.name || 'Traveler'}</Text>
          </View>
          <TouchableOpacity 
            style={styles.profileButton}
            onPress={() => navigation.navigate('Profile')}
          >
            <Text style={styles.profileIcon}>👤</Text>
          </TouchableOpacity>
        </View>
      </View>
      
      <ScrollView 
        style={styles.content}
        showsVerticalScrollIndicator={false}
      >
        {/* Quick Actions */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: colors.text }]}>
            Quick Actions
          </Text>
          <View style={styles.quickActionsContainer}>
            {quickActions.map((action) => (
              <TouchableOpacity
                key={action.id}
                style={[styles.quickActionButton, { backgroundColor: action.color }]}
                onPress={action.onPress}
              >
                <Text style={styles.quickActionIcon}>{action.icon}</Text>
                <Text style={styles.quickActionText}>{action.title}</Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>
        
        {/* Featured Attractions */}
        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Text style={[styles.sectionTitle, { color: colors.text }]}>
              Featured Attractions
            </Text>
            <TouchableOpacity onPress={() => navigation.navigate('Explore')}>
              <Text style={[styles.seeAllText, { color: colors.primary }]}>
                See All
              </Text>
            </TouchableOpacity>
          </View>
          
          <ScrollView 
            horizontal 
            showsHorizontalScrollIndicator={false}
            style={styles.attractionsScroll}
            contentContainerStyle={styles.attractionsContent}
          >
            {featuredAttractions.map((attraction) => (
              <TouchableOpacity
                key={attraction.id}
                style={[styles.attractionCard, { backgroundColor: colors.card }]}
                onPress={() => navigation.navigate('AttractionDetail', { attractionId: attraction.id })}
              >
                <Image 
                  source={attraction.image} 
                  style={styles.attractionImage}
                  resizeMode="cover"
                />
                <View style={styles.attractionInfo}>
                  <Text style={[styles.attractionName, { color: colors.text }]} numberOfLines={1}>
                    {attraction.name}
                  </Text>
                  <Text style={[styles.attractionLocation, { color: colors.textSecondary }]}>
                    {attraction.location}
                  </Text>
                  <View style={styles.ratingContainer}>
                    <Text style={styles.ratingStar}>⭐</Text>
                    <Text style={[styles.ratingText, { color: colors.textSecondary }]}>
                      {attraction.rating}
                    </Text>
                  </View>
                </View>
              </TouchableOpacity>
            ))}
          </ScrollView>
        </View>
        
        {/* Recent Activity */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: colors.text }]}>
            Recent Activity
          </Text>
          <View style={[styles.activityCard, { backgroundColor: colors.card }]}>
            <Text style={[styles.activityText, { color: colors.text }]}>
              No recent activity yet. Start exploring Rajasthan!
            </Text>
            <TouchableOpacity 
              style={[styles.exploreButton, { backgroundColor: colors.primary }]}
              onPress={() => navigation.navigate('Explore')}
            >
              <Text style={styles.exploreButtonText}>Start Exploring</Text>
            </TouchableOpacity>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  header: {
    padding: 20,
    paddingTop: 30,
  },
  headerContent: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  welcomeText: {
    fontSize: 16,
    color: '#FFFFFF',
    opacity: 0.9,
  },
  userName: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#FFFFFF',
    marginTop: 5,
  },
  profileButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: 'rgba(255, 255, 255, 0.2)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  profileIcon: {
    fontSize: 20,
  },
  content: {
    flex: 1,
  },
  section: {
    margin: 20,
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 15,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
  },
  seeAllText: {
    fontSize: 14,
    fontWeight: '600',
  },
  quickActionsContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    flexWrap: 'wrap',
  },
  quickActionButton: {
    width: (width - 60) / 2,
    height: 100,
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 15,
    elevation: 3,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
  },
  quickActionIcon: {
    fontSize: 28,
    marginBottom: 8,
  },
  quickActionText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#FFFFFF',
  },
  attractionsScroll: {
    marginBottom: 10,
  },
  attractionsContent: {
    paddingRight: 10,
  },
  attractionCard: {
    width: 200,
    borderRadius: 16,
    marginRight: 15,
    elevation: 3,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
    overflow: 'hidden',
  },
  attractionImage: {
    width: '100%',
    height: 120,
  },
  attractionInfo: {
    padding: 12,
  },
  attractionName: {
    fontSize: 16,
    fontWeight: '600',
    marginBottom: 4,
  },
  attractionLocation: {
    fontSize: 14,
    marginBottom: 8,
  },
  ratingContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  ratingStar: {
    fontSize: 14,
    marginRight: 4,
  },
  ratingText: {
    fontSize: 14,
  },
  activityCard: {
    borderRadius: 16,
    padding: 20,
    alignItems: 'center',
  },
  activityText: {
    fontSize: 16,
    textAlign: 'center',
    marginBottom: 20,
    lineHeight: 24,
  },
  exploreButton: {
    paddingVertical: 12,
    paddingHorizontal: 30,
    borderRadius: 25,
  },
  exploreButtonText: {
    color: '#FFFFFF',
    fontWeight: '600',
    fontSize: 16,
  },
});

export default HomeScreen;