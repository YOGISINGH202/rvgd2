// frontend/mobile/src/components/ItineraryDay.js
import React from 'react';
import { View, Text, StyleSheet, FlatList } from 'react-native';
import ItineraryItem from './ItineraryItem';

const ItineraryDay = ({ 
  dayNumber, 
  items = [], 
  onMoveItem, 
  onEditItem, 
  onDeleteItem,
  onAddItem 
}) => {
  const renderEmptyDay = () => (
    <View style={styles.emptyDay}>
      <Text style={styles.emptyText}>No activities planned for Day {dayNumber}</Text>
    </View>
  );

  const renderItem = ({ item, index }) => (
    <ItineraryItem
      item={item}
      index={index}
      dayNumber={dayNumber}
      onMoveItem={onMoveItem}
      onEditItem={onEditItem}
      onDeleteItem={onDeleteItem}
    />
  );

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.dayTitle}>Day {dayNumber}</Text>
      </View>
      
      <View style={styles.content}>
        {items.length === 0 ? (
          renderEmptyDay()
        ) : (
          <FlatList
            data={items}
            renderItem={renderItem}
            keyExtractor={(item) => item.id?.toString() || `${dayNumber}-${item.title}-${index}`}
            scrollEnabled={false}
          />
        )}
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: '#E0E0E0',
    overflow: 'hidden',
  },
  header: {
    backgroundColor: '#8B0000',
    padding: 16,
  },
  dayTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#FFFFFF',
    textAlign: 'center',
  },
  content: {
    padding: 16,
  },
  emptyDay: {
    padding: 24,
    alignItems: 'center',
  },
  emptyText: {
    fontSize: 16,
    color: '#999999',
    fontStyle: 'italic',
  },
});

export default ItineraryDay;
