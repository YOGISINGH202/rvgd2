// frontend/mobile/src/screens/ItineraryListScreen.js
import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, FlatList, TouchableOpacity, Alert } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useItinerary } from '../context/ItineraryContext';
import ItineraryCreationModal from '../components/ItineraryCreationModal';

const ItineraryListScreen = ({ navigation }) => {
  const { itineraries, loading, error, fetchUserItineraries, deleteItinerary } = useItinerary();
  const [showCreateModal, setShowCreateModal] = useState(false);

  useEffect(() => {
    fetchUserItineraries();
  }, []);

  const handleCreateItinerary = async (itineraryData) => {
    try {
      // The context will handle adding to the list automatically
      setShowCreateModal(false);
    } catch (err) {
      Alert.alert('Error', 'Failed to create itinerary');
    }
  };

  const handleDeleteItinerary = (itineraryId, itineraryName) => {
    Alert.alert(
      'Delete Itinerary',
      `Are you sure you want to delete "${itineraryName}"? This action cannot be undone.`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Delete',
          style: 'destructive',
          onPress: async () => {
            try {
              await deleteItinerary(itineraryId);
            } catch (err) {
              Alert.alert('Error', 'Failed to delete itinerary');
            }
          }
        }
      ]
    );
  };

  const renderItineraryItem = ({ item }) => (
    <TouchableOpacity 
      style={styles.itineraryItem}
      onPress={() => navigation.navigate('ItineraryPlanner', { itineraryId: item.id })}
    >
      <View style={styles.itineraryHeader}>
        <Text style={styles.itineraryName}>{item.name}</Text>
        <TouchableOpacity 
          onPress={() => handleDeleteItinerary(item.id, item.name)}
          style={styles.deleteButton}
        >
          <Ionicons name="trash-outline" size={20} color="#8B0000" />
        </TouchableOpacity>
      </View>
      
      <Text style={styles.itineraryDates}>
        {new Date(item.start_date).toLocaleDateString()} - {new Date(item.end_date).toLocaleDateString()}
      </Text>
      
      {item.description ? (
        <Text style={styles.itineraryDescription} numberOfLines={2}>
          {item.description}
        </Text>
      ) : null}
      
      <View style={styles.itineraryStats}>
        <View style={styles.statItem}>
          <Ionicons name="calendar-outline" size={16} color="#666666" />
          <Text style={styles.statText}>
            {Math.ceil((new Date(item.end_date) - new Date(item.start_date)) / (1000 * 60 * 60 * 24)) + 1} days
          </Text>
        </View>
        
        <View style={styles.statItem}>
          <Ionicons name="list-outline" size={16} color="#666666" />
          <Text style={styles.statText}>
            {item.items?.length || 0} activities
          </Text>
        </View>
      </View>
    </TouchableOpacity>
  );

  const renderEmptyState = () => (
    <View style={styles.emptyState}>
      <Ionicons name="calendar-outline" size={64} color="#CCCCCC" />
      <Text style={styles.emptyTitle}>No Itineraries Yet</Text>
      <Text style={styles.emptyDescription}>
        Create your first itinerary to start planning your trip
      </Text>
    </View>
  );

  if (loading && itineraries.length === 0) {
    return (
      <View style={styles.centerContainer}>
        <Text>Loading itineraries...</Text>
      </View>
    );
  }

  if (error) {
    return (
      <View style={styles.centerContainer}>
        <Text style={styles.errorText}>Error: {error}</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>My Itineraries</Text>
        <TouchableOpacity 
          style={styles.addButton}
          onPress={() => setShowCreateModal(true)}
        >
          <Ionicons name="add" size={24} color="#FFFFFF" />
        </TouchableOpacity>
      </View>

      {itineraries.length === 0 ? (
        renderEmptyState()
      ) : (
        <FlatList
          data={itineraries}
          renderItem={renderItineraryItem}
          keyExtractor={(item) => item.id.toString()}
          contentContainerStyle={styles.listContainer}
          showsVerticalScrollIndicator={false}
        />
      )}

      <ItineraryCreationModal
        visible={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        onCreate={handleCreateItinerary}
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: '#8B0000',
    paddingHorizontal: 16,
    paddingVertical: 20,
  },
  title: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#FFFFFF',
  },
  addButton: {
    backgroundColor: 'rgba(255, 255, 255, 0.2)',
    width: 40,
    height: 40,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
  },
  listContainer: {
    padding: 16,
  },
  itineraryItem: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    borderWidth: 1,
    borderColor: '#E0E0E0',
  },
  itineraryHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  itineraryName: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333333',
    flex: 1,
  },
  deleteButton: {
    padding: 8,
  },
  itineraryDates: {
    fontSize: 14,
    color: '#666666',
    marginBottom: 8,
  },
  itineraryDescription: {
    fontSize: 14,
    color: '#666666',
    marginBottom: 12,
  },
  itineraryStats: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  statItem: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  statText: {
    fontSize: 12,
    color: '#666666',
    marginLeft: 4,
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  errorText: {
    fontSize: 16,
    color: '#8B0000',
  },
  emptyState: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 32,
  },
  emptyTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333333',
    marginTop: 16,
    marginBottom: 8,
  },
  emptyDescription: {
    fontSize: 16,
    color: '#666666',
    textAlign: 'center',
  },
});

export default ItineraryListScreen;
