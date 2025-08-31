// frontend/mobile/src/components/ItineraryItem.js
import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { format } from 'date-fns';

const ItineraryItem = ({ 
  item, 
  index, 
  dayNumber, 
  onMoveItem, 
  onEditItem, 
  onDeleteItem 
}) => {
  const formatTime = (timeString) => {
    if (!timeString) return '';
    // Assuming timeString is in HH:MM:SS format
    const [hours, minutes] = timeString.split(':');
    return `${hours}:${minutes}`;
  };

  const getTimeDisplay = () => {
    if (item.start_time && item.end_time) {
      return `${formatTime(item.start_time)} - ${formatTime(item.end_time)}`;
    } else if (item.start_time) {
      return `Starts at ${formatTime(item.start_time)}`;
    } else if (item.end_time) {
      return `Ends at ${formatTime(item.end_time)}`;
    }
    return '';
  };

  return (
    <View style={styles.container}>
      <View style={styles.dragHandle}>
        <Ionicons name="reorder-three-outline" size={24} color="#999999" />
      </View>
      
      <View style={styles.content}>
        <View style={styles.header}>
          <Text style={styles.title}>{item.title}</Text>
          {getTimeDisplay() ? (
            <Text style={styles.time}>{getTimeDisplay()}</Text>
          ) : null}
        </View>
        
        {item.description ? (
          <Text style={styles.description} numberOfLines={2}>
            {item.description}
          </Text>
        ) : null}
        
        {item.poi ? (
          <View style={styles.locationContainer}>
            <Ionicons name="location-outline" size={16} color="#8B0000" />
            <Text style={styles.location}>{item.poi.name}</Text>
          </View>
        ) : null}
        
        {item.estimated_cost > 0 ? (
          <Text style={styles.cost}>₹{item.estimated_cost.toFixed(2)}</Text>
        ) : null}
      </View>
      
      <View style={styles.actions}>
        <TouchableOpacity 
          style={styles.actionButton}
          onPress={() => onEditItem(item)}
        >
          <Ionicons name="pencil-outline" size={20} color="#8B0000" />
        </TouchableOpacity>
        
        <TouchableOpacity 
          style={styles.actionButton}
          onPress={() => onDeleteItem(item.id)}
        >
          <Ionicons name="trash-outline" size={20} color="#8B0000" />
        </TouchableOpacity>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    backgroundColor: '#F8F8F8',
    borderRadius: 8,
    marginBottom: 12,
    padding: 12,
    borderWidth: 1,
    borderColor: '#E0E0E0',
  },
  dragHandle: {
    justifyContent: 'center',
    marginRight: 12,
    opacity: 0.7,
  },
  content: {
    flex: 1,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 4,
  },
  title: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333333',
    flex: 1,
  },
  time: {
    fontSize: 12,
    color: '#666666',
    marginLeft: 8,
  },
  description: {
    fontSize: 14,
    color: '#666666',
    marginBottom: 8,
  },
  locationContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  location: {
    fontSize: 12,
    color: '#8B0000',
    marginLeft: 4,
  },
  cost: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#2E7D32',
  },
  actions: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  actionButton: {
    padding: 8,
    marginLeft: 8,
  },
});

export default ItineraryItem;
