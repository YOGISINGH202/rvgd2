// mobile/src/screens/ProfileScreen.js
import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Image,
  TouchableOpacity,
  FlatList,
  Alert
} from 'react-native';
import axios from '../services/apiClient';
import { useAuth } from '../context/AuthContext';

const ProfileScreen = () => {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    try {
      const response = await axios.get(`/users/profile?user_id=${user?.id || 1}`);
      setProfile(response.data);
    } catch (err) {
      console.error('Error fetching profile:', err);
      Alert.alert('Error', 'Failed to load profile');
    } finally {
      setLoading(false);
    }
  };

  const renderOverview = () => (
    <View style={styles.overviewContainer}>
      {/* Stats Cards */}
      <View style={styles.statsRow}>
        <View style={styles.statCard}>
          <Text style={styles.statNumber}>{profile?.total_visits || 0}</Text>
          <Text style={styles.statLabel}>Visits</Text>
        </View>
        <View style={styles.statCard}>
          <Text style={styles.statNumber}>{profile?.points || 0}</Text>
          <Text style={styles.statLabel}>Points</Text>
        </View>
        <View style={styles.statCard}>
          <Text style={styles.statNumber}>{profile?.rank || '-'}</Text>
          <Text style={styles.statLabel}>Rank</Text>
        </View>
      </View>

      {/* Badges Section */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Achievements</Text>
        {profile?.badges && profile.badges.length > 0 ? (
          <View style={styles.badgesContainer}>
            {profile.badges.map((badge, index) => (
              <View key={badge.id} style={styles.badgeItem}>
                <Image 
                  source={{ uri: badge.icon_url || 'https://via.placeholder.com/40' }} 
                  style={styles.badgeIcon}
                />
                <Text style={styles.badgeName}>{badge.name}</Text>
              </View>
            ))}
          </View>
        ) : (
          <Text style={styles.emptyText}>No badges earned yet</Text>
        )}
      </View>

      {/* Social Stats */}
      <View style={styles.socialStats}>
        <TouchableOpacity style={styles.socialStat}>
          <Text style={styles.socialNumber}>{profile?.followers_count || 0}</Text>
          <Text style={styles.socialLabel}>Followers</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.socialStat}>
          <Text style={styles.socialNumber}>{profile?.following_count || 0}</Text>
          <Text style={styles.socialLabel}>Following</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.socialStat}>
          <Text style={styles.socialNumber}>{profile?.posts?.length || 0}</Text>
          <Text style={styles.socialLabel}>Posts</Text>
        </TouchableOpacity>
      </View>

      {/* Last Visit */}
      <View style={styles.lastVisitCard}>
        <Text style={styles.lastVisitLabel}>Last Visit</Text>
        <Text style={styles.lastVisitValue}>
          {profile?.last_visited 
            ? new Date(profile.last_visited).toLocaleDateString() 
            : 'No visits yet'}
        </Text>
      </View>
    </View>
  );

  const renderPosts = () => (
    <View style={styles.postsContainer}>
      {profile?.posts && profile.posts.length > 0 ? (
        <FlatList
          data={profile.posts}
          keyExtractor={(item) => item.id.toString()}
          renderItem={({ item }) => (
            <View style={styles.postCard}>
              {item.image_url && (
                <Image source={{ uri: item.image_url }} style={styles.postImage} />
              )}
              <View style={styles.postContent}>
                <Text style={styles.postTitle}>{item.title}</Text>
                <Text style={styles.postContentText} numberOfLines={2}>
                  {item.content}
                </Text>
                <View style={styles.postMeta}>
                  <Text style={styles.postDate}>
                    {new Date(item.created_at).toLocaleDateString()}
                  </Text>
                  <View style={styles.postStats}>
                    <Text style={styles.postStat}>👍 {item.likes_count}</Text>
                    <Text style={styles.postStat}>💬 {item.comments_count}</Text>
                  </View>
                </View>
              </View>
            </View>
          )}
        />
      ) : (
        <Text style={styles.emptyText}>No posts yet</Text>
      )}
    </View>
  );

  const renderTravelHistory = () => (
    <View style={styles.travelHistoryContainer}>
      {profile?.travel_history && profile.travel_history.length > 0 ? (
        profile.travel_history.map((visit, index) => (
          <View key={index} style={styles.visitItem}>
            <View style={styles.visitIcon}>
              <Text style={styles.visitIconText}>📍</Text>
            </View>
            <View style={styles.visitContent}>
              <Text style={styles.visitName}>{visit.poi_name || `POI ${visit.poi_id}`}</Text>
              <Text style={styles.visitDate}>
                {new Date(visit.timestamp).toLocaleDateString()}
              </Text>
            </View>
          </View>
        ))
      ) : (
        <Text style={styles.emptyText}>No travel history yet</Text>
      )}
    </View>
  );

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <Text>Loading profile...</Text>
      </View>
    );
  }

  return (
    <ScrollView style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <Image 
          source={{ uri: profile?.avatar_url || 'https://via.placeholder.com/100' }} 
          style={styles.avatar}
        />
        <View style={styles.headerInfo}>
          <Text style={styles.userName}>{profile?.name || 'User'}</Text>
          <Text style={styles.userLocation}>{profile?.country || 'India'}</Text>
          {profile?.is_verified && (
            <View style={styles.verifiedBadge}>
              <Text style={styles.verifiedText}>✓ Verified</Text>
            </View>
          )}
        </View>
      </View>

      {/* Bio */}
      {profile?.bio && (
        <View style={styles.bioContainer}>
          <Text style={styles.bioText}>{profile.bio}</Text>
        </View>
      )}

      {/* Tab Navigation */}
      <View style={styles.tabContainer}>
        <TouchableOpacity 
          style={[styles.tab, activeTab === 'overview' && styles.activeTab]}
          onPress={() => setActiveTab('overview')}
        >
          <Text style={[styles.tabText, activeTab === 'overview' && styles.activeTabText]}>
            Overview
          </Text>
        </TouchableOpacity>
        <TouchableOpacity 
          style={[styles.tab, activeTab === 'posts' && styles.activeTab]}
          onPress={() => setActiveTab('posts')}
        >
          <Text style={[styles.tabText, activeTab === 'posts' && styles.activeTabText]}>
            Posts
          </Text>
        </TouchableOpacity>
        <TouchableOpacity 
          style={[styles.tab, activeTab === 'history' && styles.activeTab]}
          onPress={() => setActiveTab('history')}
        >
          <Text style={[styles.tabText, activeTab === 'history' && styles.activeTabText]}>
            Travel History
          </Text>
        </TouchableOpacity>
      </View>

      {/* Content */}
      {activeTab === 'overview' && renderOverview()}
      {activeTab === 'posts' && renderPosts()}
      {activeTab === 'history' && renderTravelHistory()}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    flexDirection: 'row',
    padding: 20,
    backgroundColor: '#8B0000',
  },
  avatar: {
    width: 80,
    height: 80,
    borderRadius: 40,
    borderWidth: 3,
    borderColor: '#FFD700',
  },
  headerInfo: {
    marginLeft: 15,
    justifyContent: 'center',
  },
  userName: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 5,
  },
  userLocation: {
    fontSize: 16,
    color: '#FFD700',
    marginBottom: 5,
  },
  verifiedBadge: {
    backgroundColor: '#4CAF50',
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 10,
  },
  verifiedText: {
    color: '#fff',
    fontSize: 12,
    fontWeight: 'bold',
  },
  bioContainer: {
    paddingHorizontal: 20,
    paddingVertical: 15,
    backgroundColor: '#f5f5f5',
  },
  bioText: {
    fontSize: 16,
    color: '#333',
    fontStyle: 'italic',
  },
  tabContainer: {
    flexDirection: 'row',
    backgroundColor: '#8B0000',
    paddingHorizontal: 10,
  },
  tab: {
    flex: 1,
    paddingVertical: 15,
    alignItems: 'center',
  },
  activeTab: {
    borderBottomWidth: 3,
    borderBottomColor: '#FFD700',
  },
  tabText: {
    color: '#ccc',
    fontSize: 16,
    fontWeight: '500',
  },
  activeTabText: {
    color: '#FFD700',
    fontWeight: 'bold',
  },
  overviewContainer: {
    padding: 20,
  },
  statsRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 20,
  },
  statCard: {
    backgroundColor: '#8B0000',
    padding: 15,
    borderRadius: 10,
    alignItems: 'center',
    flex: 1,
    marginHorizontal: 5,
  },
  statNumber: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#FFD700',
  },
  statLabel: {
    fontSize: 14,
    color: '#fff',
    marginTop: 5,
  },
  section: {
    marginBottom: 25,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#8B0000',
    marginBottom: 10,
  },
  badgesContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
  },
  badgeItem: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#f0f0f0',
    padding: 10,
    borderRadius: 8,
    marginRight: 10,
    marginBottom: 10,
  },
  badgeIcon: {
    width: 30,
    height: 30,
    marginRight: 8,
  },
  badgeName: {
    fontSize: 14,
    fontWeight: '500',
  },
  socialStats: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    backgroundColor: '#8B0000',
    padding: 15,
    borderRadius: 10,
    marginBottom: 20,
  },
  socialStat: {
    alignItems: 'center',
  },
  socialNumber: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#FFD700',
  },
  socialLabel: {
    fontSize: 14,
    color: '#fff',
    marginTop: 5,
  },
  lastVisitCard: {
    backgroundColor: '#f0f8ff',
    padding: 15,
    borderRadius: 10,
    borderWidth: 1,
    borderColor: '#87CEEB',
  },
  lastVisitLabel: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#8B0000',
    marginBottom: 5,
  },
  lastVisitValue: {
    fontSize: 18,
    color: '#333',
  },
  emptyText: {
    textAlign: 'center',
    color: '#666',
    fontStyle: 'italic',
    padding: 20,
  },
  postsContainer: {
    padding: 15,
  },
  postCard: {
    backgroundColor: '#fff',
    borderRadius: 10,
    marginBottom: 15,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  postImage: {
    width: '100%',
    height: 200,
    borderTopLeftRadius: 10,
    borderTopRightRadius: 10,
  },
  postContent: {
    padding: 15,
  },
  postTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 5,
  },
  postContentText: {
    fontSize: 14,
    color: '#666',
    marginBottom: 10,
    lineHeight: 20,
  },
  postMeta: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  postDate: {
    fontSize: 12,
    color: '#999',
  },
  postStats: {
    flexDirection: 'row',
  },
  postStat: {
    fontSize: 12,
    color: '#8B0000',
    marginLeft: 15,
  },
  travelHistoryContainer: {
    padding: 15,
  },
  visitItem: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#f9f9f9',
    padding: 15,
    borderRadius: 8,
    marginBottom: 10,
  },
  visitIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#8B0000',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 15,
  },
  visitIconText: {
    fontSize: 20,
  },
  visitContent: {
    flex: 1,
  },
  visitName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
  },
  visitDate: {
    fontSize: 14,
    color: '#666',
    marginTop: 2,
  },
});

export default ProfileScreen;