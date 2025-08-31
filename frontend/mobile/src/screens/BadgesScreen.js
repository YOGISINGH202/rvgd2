// frontend/mobile/src/screens/BadgesScreen.js
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  FlatList,
  StyleSheet,
  RefreshControl,
  Alert,
  TouchableOpacity
} from 'react-native';
import Icon from 'react-native-vector-icons/Ionicons';
import socialService from '../services/socialService';

const BadgesScreen = () => {
  const [badges, setBadges] = useState([]);
  const [userBadges, setUserBadges] = useState([]);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [userId] = useState(1); // In real app, get from auth context

  useEffect(() => {
    loadBadges();
  }, []);

  const loadBadges = async () => {
    if (loading) return;
    
    setLoading(true);
    try {
      const allBadges = await socialService.getBadges();
      const userBadgesData = await socialService.getUserBadges(userId);
      
      // Mark which badges user has earned
      const badgesWithStatus = allBadges.map(badge => ({
        ...badge,
        earned: userBadgesData.some(ub => ub.id === badge.id)
      }));
      
      setBadges(badgesWithStatus);
      setUserBadges(userBadgesData);
    } catch (error) {
      console.error('Error loading badges:', error);
      Alert.alert('Error', 'Failed to load badges');
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    try {
      const allBadges = await socialService.getBadges();
      const userBadgesData = await socialService.getUserBadges(userId);
      
      const badgesWithStatus = allBadges.map(badge => ({
        ...badge,
        earned: userBadgesData.some(ub => ub.id === badge.id)
      }));
      
      setBadges(badgesWithStatus);
      setUserBadges(userBadgesData);
    } catch (error) {
      console.error('Error refreshing badges:', error);
      Alert.alert('Error', 'Failed to refresh badges');
    } finally {
      setRefreshing(false);
    }
  };

  const getBadgeIcon = (category) => {
    switch (category) {
      case 'social': return 'people';
      case 'explorer': return 'location';
      case 'culture': return 'book';
      case 'achievement': return 'trophy';
      default: return 'star';
    }
  };

  const getBadgeColor = (earned) => {
    return earned ? '#800000' : '#CCCCCC';
  };

  const renderBadge = ({ item }) => (
    <View style={[
      styles.badgeCard,
      item.earned && styles.earnedBadge
    ]}>
      <View style={styles.badgeIconContainer}>
        <Icon 
          name={getBadgeIcon(item.category)} 
          size={40} 
          color={getBadgeColor(item.earned)} 
        />
      </View>
      
      <View style={styles.badgeInfo}>
        <Text style={[
          styles.badgeName,
          item.earned && styles.earnedBadgeName
        ]}>
          {item.name}
        </Text>
        <Text style={styles.badgeDescription}>
          {item.description}
        </Text>
        <View style={styles.badgeFooter}>
          <Text style={styles.badgeCategory}>
            {item.category.charAt(0).toUpperCase() + item.category.slice(1)}
          </Text>
          {item.points_required > 0 && (
            <Text style={styles.badgePoints}>
              {item.points_required} pts
            </Text>
          )}
        </View>
      </View>
      
      {item.earned && (
        <View style={styles.earnedBadgeIndicator}>
          <Icon name="checkmark-circle" size={24} color="#50C878" />
        </View>
      )}
    </View>
  );

  const renderHeader = () => (
    <View style={styles.header}>
      <Text style={styles.headerTitle}>🏅 Your Badges</Text>
      <Text style={styles.headerSubtitle}>
        {userBadges.length} of {badges.length} earned
      </Text>
    </View>
  );

  const renderEmpty = () => (
    <View style={styles.emptyContainer}>
      <Icon name="ribbon-outline" size={64} color="#D4AF37" />
      <Text style={styles.emptyTitle}>No badges yet</Text>
      <Text style={styles.emptyDescription}>
        Complete activities to earn badges and show off your achievements!
      </Text>
    </View>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={badges}
        renderItem={renderBadge}
        keyExtractor={(item) => item.id.toString()}
        ListHeaderComponent={renderHeader}
        ListEmptyComponent={renderEmpty}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={onRefresh}
            colors={['#800000', '#D4AF37']}
          />
        }
        contentContainerStyle={badges.length === 0 ? styles.emptyContent : styles.listContent}
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FFF8E1',
  },
  header: {
    padding: 20,
    backgroundColor: '#800000',
    alignItems: 'center',
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#FFFFFF',
    marginBottom: 4,
  },
  headerSubtitle: {
    fontSize: 16,
    color: '#F5DEB3',
  },
  listContent: {
    padding: 16,
  },
  badgeCard: {
    flexDirection: 'row',
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 1,
    },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  earnedBadge: {
    backgroundColor: '#FFF0E0',
    borderWidth: 1,
    borderColor: '#D4AF37',
  },
  badgeIconContainer: {
    marginRight: 16,
    justifyContent: 'center',
  },
  badgeInfo: {
    flex: 1,
    justifyContent: 'center',
  },
  badgeName: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#CCCCCC',
    marginBottom: 4,
  },
  earnedBadgeName: {
    color: '#800000',
  },
  badgeDescription: {
    fontSize: 14,
    color: '#666666',
    marginBottom: 8,
    lineHeight: 20,
  },
  badgeFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  badgeCategory: {
    fontSize: 12,
    color: '#D4AF37',
    fontWeight: 'bold',
    textTransform: 'uppercase',
  },
  badgePoints: {
    fontSize: 12,
    color: '#800000',
    fontWeight: 'bold',
  },
  earnedBadgeIndicator: {
    justifyContent: 'center',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 32,
  },
  emptyContent: {
    flex: 1,
  },
  emptyTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#800000',
    marginTop: 16,
    marginBottom: 8,
  },
  emptyDescription: {
    fontSize: 16,
    color: '#666666',
    textAlign: 'center',
    lineHeight: 24,
  },
});

export default BadgesScreen;
