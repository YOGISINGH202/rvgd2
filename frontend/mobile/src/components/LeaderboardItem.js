import React from 'react';
import {
  View,
  Text,
  Image,
  StyleSheet,
  TouchableOpacity
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';

const LeaderboardItem = ({ 
  user, 
  rank, 
  isCurrentUser = false,
  onPress 
}) => {
  const getRankIcon = () => {
    switch (rank) {
      case 1:
        return <Ionicons name="trophy" size={24} color="#FFD700" />;
      case 2:
        return <Ionicons name="trophy" size={24} color="#C0C0C0" />;
      case 3:
        return <Ionicons name="trophy" size={24} color="#CD7F32" />;
      default:
        return (
          <View style={styles.rankNumberContainer}>
            <Text style={styles.rankNumber}>{rank}</Text>
          </View>
        );
    }
  };

  return (
    <TouchableOpacity 
      style={[styles.container, isCurrentUser && styles.currentUserContainer]}
      onPress={() => onPress && onPress(user.user_id)}
    >
      <View style={styles.rankContainer}>
        {getRankIcon()}
      </View>

      <View style={styles.userInfo}>
        {user.user_avatar ? (
          <Image source={{ uri: user.user_avatar }} style={styles.avatar} />
        ) : (
          <View style={styles.avatarPlaceholder}>
            <Ionicons name="person" size={16} color="#666" />
          </View>
        )}
        <Text style={[styles.userName, isCurrentUser && styles.currentUserText]}>
          {user.user_name || `User ${user.user_id}`}
        </Text>
      </View>

      <View style={styles.pointsContainer}>
        <Text style={[styles.points, isCurrentUser && styles.currentUserText]}>
          {user.total_points} pts
        </Text>
      </View>

      {user.streak_days > 0 && (
        <View style={styles.streakContainer}>
          <Ionicons name="flame" size={16} color="#FF6B35" />
          <Text style={styles.streakText}>{user.streak_days}</Text>
        </View>
      )}
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    marginHorizontal: 16,
    marginVertical: 4,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 1,
    },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  currentUserContainer: {
    backgroundColor: '#E3F2FD',
    borderWidth: 1,
    borderColor: '#4A90E2',
  },
  rankContainer: {
    width: 40,
    alignItems: 'center',
    marginRight: 12,
  },
  rankNumberContainer: {
    width: 24,
    height: 24,
    borderRadius: 12,
    backgroundColor: '#F0F0F0',
    justifyContent: 'center',
    alignItems: 'center',
  },
  rankNumber: {
    fontSize: 14,
    fontWeight: '600',
    color: '#666',
  },
  userInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  avatar: {
    width: 32,
    height: 32,
    borderRadius: 16,
    marginRight: 12,
  },
  avatarPlaceholder: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: '#F0F0F0',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  userName: {
    fontSize: 16,
    fontWeight: '500',
    color: '#333',
  },
  currentUserText: {
    color: '#1976D2',
    fontWeight: '600',
  },
  pointsContainer: {
    marginRight: 16,
  },
  points: {
    fontSize: 16,
    fontWeight: '600',
    color: '#4A90E2',
  },
  streakContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  streakText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#FF6B35',
    marginLeft: 4,
  },
});

export default LeaderboardItem;