// mobile/src/components/BadgeDisplay.js
import React from 'react';
import { View, Text, StyleSheet, Image } from 'react-native';

const BadgeDisplay = ({ badge, size = 30 }) => {
  return (
    <View style={[styles.container, { width: size, height: size }]}>
      {badge?.icon_url ? (
        <Image 
          source={{ uri: badge.icon_url }} 
          style={[styles.icon, { width: size, height: size }]}
        />
      ) : (
        <View style={[styles.placeholder, { width: size, height: size }]} />
      )}
      <Text style={styles.name} numberOfLines={1}>
        {badge?.name}
      </Text>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    alignItems: 'center',
    margin: 4,
  },
  icon: {
    resizeMode: 'contain',
  },
  placeholder: {
    backgroundColor: '#f0f0f0',
    borderRadius: 4,
  },
  name: {
    fontSize: 10,
    marginTop: 2,
    textAlign: 'center',
  },
});

export default BadgeDisplay;
