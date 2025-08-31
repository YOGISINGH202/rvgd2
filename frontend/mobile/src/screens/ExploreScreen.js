// frontend/mobile/src/screens/ExploreScreen.js
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  FlatList,
  StyleSheet,
  RefreshControl,
  Alert,
  Platform,
  TouchableOpacity
} from 'react-native';
import GemDetailCard from '../components/GemDetailCard';
import { useLocation } from '../hooks/useLocation';
import GemSubmitForm from '../components/GemSubmitForm';
import { useAuth } from '../context/AuthContext';

// Update the component to include location-based discovery
const ExploreScreen = ({ navigation }) => {
  const [gems, setGems] = useState([]);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [showSubmitForm, setShowSubmitForm] = useState(false);
  const { user } = useAuth();
  const { location, getLocation } = useLocation();

  useEffect(() => {
    getLocation();
    fetchNearbyGems();
  }, [location]);

  const fetchNearbyGems = async () => {
    if (loading || !location) return;
    
    setLoading(true);
    try {
      // For Android, use local IP; for iOS simulator, use localhost
      const apiUrl = Platform.OS === 'android' 
        ? 'http://10.0.2.2:8000' 
        : 'http://localhost:8000';

      // First try expanding radius discovery
      let response = await fetch(
        `${apiUrl}/gems/discover?latitude=${location.latitude}&longitude=${location.longitude}&max_radius_km=15`
      );
      
      // If that fails, fall back to simple nearby
      if (!response.ok) {
        response = await fetch(
          `${apiUrl}/gems/nearby?latitude=${location.latitude}&longitude=${location.longitude}&radius_km=5`
        );
      }

      if (!response.ok) {
        throw new Error('Failed to fetch gems');
      }
      
      const data = await response.json();
      setGems(data);
    } catch (error) {
      console.error('Error fetching gems:', error);
      Alert.alert("Error", "Could not load gems. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleGemPress = (gem) => {
    navigation.navigate('GemPosts', { gem });
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await fetchNearbyGems();
    setRefreshing(false);
  };

  const handleSubmissionComplete = () => {
    setShowSubmitForm(false);
    fetchNearbyGems(); // Refresh the list
  };

  if (showSubmitForm) {
    return (
      <GemSubmitForm 
        onSubmit={handleSubmissionComplete}
        onCancel={() => setShowSubmitForm(false)}
      />
    );
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Hidden Gems</Text>
        {user && (
          <TouchableOpacity 
            style={styles.submitButton}
            onPress={() => setShowSubmitForm(true)}
          >
            <Text style={styles.submitButtonText}>➕ Submit Gem</Text>
          </TouchableOpacity>
        )}
      </View>

      {!user && (
        <View style={styles.loginPrompt}>
          <Text style={styles.loginText}>
            Login to submit and vote for hidden gems!
          </Text>
        </View>
      )}

      <FlatList
        data={gems}
        renderItem={({ item }) => (
          <GemDetailCard 
            gem={item} 
            onPress={handleGemPress}
          />
        )}
        keyExtractor={(item) => item.id.toString()}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
        showsVerticalScrollIndicator={false}
        contentContainerStyle={styles.listContent}
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Text style={styles.emptyText}>
              No hidden gems yet. Be the first to submit one!
            </Text>
          </View>
        }
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    backgroundColor: '#800000',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#FFFFFF',
  },
  submitButton: {
    backgroundColor: '#D4AF37',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
  },
  submitButtonText: {
    color: '#FFFFFF',
    fontWeight: 'bold',
    fontSize: 14,
  },
  loginPrompt: {
    backgroundColor: '#FFF8E1',
    padding: 16,
    margin: 16,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#D4AF37',
  },
  loginText: {
    textAlign: 'center',
    color: '#800000',
    fontSize: 16,
    fontWeight: '600',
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
  },
});

export default ExploreScreen;