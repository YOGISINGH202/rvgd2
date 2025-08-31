// frontend/mobile/src/components/ItineraryPlanner.js
import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, Alert } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import ItineraryDay from './ItineraryDay';
import { useItinerary } from '../hooks/useItinerary';

const ItineraryPlanner = ({ itineraryId, onItineraryCreated }) => {
  const {
    itinerary,
    loading,
    error,
    createItinerary,
    updateItinerary,
    addItineraryItem,
    updateItineraryItem,
    deleteItineraryItem,
    reorderItineraryItems
  } = useItinerary(itineraryId);

  const [days, setDays] = useState([]);
  const [isCreating, setIsCreating] = useState(!itineraryId);

  // Initialize days when itinerary loads
  useEffect(() => {
    if (itinerary) {
      initializeDays(itinerary);
    }
  }, [itinerary]);

  const initializeDays = (itineraryData) => {
    const dayCount = Math.ceil((new Date(itineraryData.end_date) - new Date(itineraryData.start_date)) / (1000 * 60 * 60 * 24)) + 1;
    const newDays = [];
    
    for (let i = 1; i <= dayCount; i++) {
      const dayItems = itineraryData.items.filter(item => item.day_number === i)
        .sort((a, b) => a.order - b.order);
      newDays.push({
        number: i,
        items: dayItems
      });
    }
    
    setDays(newDays);
  };

  const handleCreateItinerary = async (itineraryData) => {
    try {
      const newItinerary = await createItinerary(itineraryData);
      if (newItinerary && onItineraryCreated) {
        onItineraryCreated(newItinerary.id);
        setIsCreating(false);
      }
    } catch (err) {
      Alert.alert('Error', 'Failed to create itinerary');
    }
  };

  const handleAddItem = (dayNumber) => {
    // Navigate to add item screen or show modal
    console.log(`Add item to day ${dayNumber}`);
  };

  const handleEditItem = (item) => {
    // Navigate to edit item screen or show modal
    console.log('Edit item:', item);
  };

  const handleDeleteItem = async (itemId) => {
    Alert.alert(
      'Delete Item',
      'Are you sure you want to delete this item?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Delete',
          style: 'destructive',
          onPress: async () => {
            try {
              await deleteItineraryItem(itemId);
            } catch (err) {
              Alert.alert('Error', 'Failed to delete item');
            }
          }
        }
      ]
    );
  };

  const handleMoveItem = (fromDay, fromIndex, toDay, toIndex) => {
    // Handle drag and drop logic
    console.log(`Move item from day ${fromDay}, index ${fromIndex} to day ${toDay}, index ${toIndex}`);
  };

  if (loading && !itinerary) {
    return (
      <View style={styles.centerContainer}>
        <Text>Loading itinerary...</Text>
      </View>
    );
  }

  if (error) {
    return (
      <View style={styles.centerContainer}>
        <Text>Error: {error}</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>
          {itinerary ? itinerary.name : 'Create New Itinerary'}
        </Text>
        
        {itinerary && (
          <TouchableOpacity style={styles.editButton}>
            <Ionicons name="pencil-outline" size={20} color="#FFFFFF" />
          </TouchableOpacity>
        )}
      </View>

      <ScrollView style={styles.content}>
        {days.map((day) => (
          <ItineraryDay
            key={day.number}
            dayNumber={day.number}
            items={day.items}
            onAddItem={() => handleAddItem(day.number)}
            onEditItem={handleEditItem}
            onDeleteItem={handleDeleteItem}
            onMoveItem={handleMoveItem}
          />
        ))}
      </ScrollView>

      {itinerary && (
        <View style={styles.footer}>
          <TouchableOpacity style={styles.addButton}>
            <Ionicons name="add-circle-outline" size={24} color="#FFFFFF" />
            <Text style={styles.addButtonText}>Add Activity</Text>
          </TouchableOpacity>
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
  },
  header: {
    backgroundColor: '#8B0000',
    paddingHorizontal: 16,
    paddingVertical: 20,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  title: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#FFFFFF',
    flex: 1,
  },
  editButton: {
    padding: 8,
  },
  content: {
    flex: 1,
    padding: 16,
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  footer: {
    padding: 16,
    backgroundColor: '#FFFFFF',
    borderTopWidth: 1,
    borderTopColor: '#E0E0E0',
  },
  addButton: {
    backgroundColor: '#8B0000',
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    padding: 16,
    borderRadius: 12,
  },
  addButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: 'bold',
    marginLeft: 8,
  },
});

export default ItineraryPlanner;
