import React, { useState, useEffect } from 'react';
import { View, TouchableOpacity, Text, StyleSheet } from 'react-native';
import Sound from 'react-native-sound';

const AudioPlayer = ({ audioUrl, onPlayStart, onPlayStop }) => {
  const [isPlaying, setIsPlaying] = useState(false);
  const [sound, setSound] = useState(null);

  useEffect(() => {
    if (audioUrl) {
      const soundInstance = new Sound(audioUrl, '', (error) => {
        if (error) {
          console.error('Failed to load audio:', error);
          return;
        }
        setSound(soundInstance);
      });
      return () => {
        if (sound) {
          sound.release();
        }
      };
    }
  }, [audioUrl]);

  const togglePlayback = () => {
    if (sound) {
      if (isPlaying) {
        sound.pause();
        setIsPlaying(false);
        onPlayStop?.();
      } else {
        sound.play(() => {
          setIsPlaying(false);
          onPlayStop?.();
        });
        setIsPlaying(true);
        onPlayStart?.();
      }
    }
  };

  return (
    <View style={styles.container}>
      <TouchableOpacity style={styles.playButton} onPress={togglePlayback}>
        <Text>{isPlaying ? 'Pause' : 'Play'}</Text>
      </TouchableOpacity>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    alignItems: 'center',
    justifyContent: 'center',
    marginVertical: 20,
  },
  playButton: {
    backgroundColor: '#D4AF37',
    padding: 16,
    borderRadius: 8,
  },
});

export default AudioPlayer;
