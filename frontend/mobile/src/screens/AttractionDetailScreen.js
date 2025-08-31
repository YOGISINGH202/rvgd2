import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, Image, ActivityIndicator } from 'react-native';
import AudioPlayer from '../components/AudioPlayer';
import apiClient from '../services/apiClient';

const AttractionDetailScreen = ({ route }) => {
  const { id } = route.params;
  const [attraction, setAttraction] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAttraction = async () => {
      try {
        const data = await apiClient.getPOIById(id);
        setAttraction(data);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    };

    fetchAttraction();
  }, [id]);

  if (loading) {
    return <ActivityIndicator size="large" />;
  }

  if (!attraction) {
    return <Text>Attraction not found</Text>;
  }

  return (
    <ScrollView style={styles.container}>
      <Image source={{ uri: attraction.image_url }} style={styles.image} />
      <View style={styles.content}>
        <Text style={styles.title}>{attraction.name}</Text>
        <Text style={styles.description}>{attraction.description}</Text>
        {attraction.audio_url && <AudioPlayer audioUrl={attraction.audio_url} />}
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  image: {
    width: '100%',
    height: 250,
  },
  content: {
    padding: 20,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 10,
  },
  description: {
    fontSize: 16,
  },
});

export default AttractionDetailScreen;