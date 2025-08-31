// frontend/mobile/src/screens/ItineraryPlannerScreen.js
import React, { useState } from 'react';
import { View, StyleSheet } from 'react-native';
import ItineraryPlanner from '../components/ItineraryPlanner';

const ItineraryPlannerScreen = ({ route, navigation }) => {
  const { itineraryId } = route.params || {};
  const [currentItineraryId, setCurrentItineraryId] = useState(itineraryId);

  const handleItineraryCreated = (newItineraryId) => {
    setCurrentItineraryId(newItineraryId);
    // Update navigation params if needed
    navigation.setParams({ itineraryId: newItineraryId });
  };

  return (
    <View style={styles.container}>
      <ItineraryPlanner 
        itineraryId={currentItineraryId}
        onItineraryCreated={handleItineraryCreated}
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
  },
});

export default ItineraryPlannerScreen;
