// mobile/src/components/PostForm.js
import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert,
  Image
} from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import { Ionicons } from '@expo/vector-icons';

const PostForm = ({ onSubmit }) => {
  const [content, setContent] = useState('');
  const [image, setImage] = useState(null);

  const pickImage = async () => {
    let result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.Images,
      allowsEditing: true,
      aspect: [4, 3],
      quality: 1,
    });

    if (!result.canceled) {
      setImage(result.assets[0]);
    }
  };

  const handleSubmit = async () => {
    if (!content.trim() && !image) {
      Alert.alert("Error", "Please add a caption or image");
      return;
    }

    try {
      const formData = new FormData();
      formData.append('user_id', '1'); // Replace with actual user ID
      formData.append('content', content);

      if (image) {
        formData.append('image', {
          uri: image.uri,
          type: 'image/jpeg',
          name: 'post.jpg',
        });
      }

      const res = await fetch('http://localhost:8000/social/posts', {
        method: 'POST',
        body: formData,
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      if (res.ok) {
        Alert.alert("Success", "Post shared! You earned 15 points.");
        setContent('');
        setImage(null);
        onSubmit && onSubmit();
      } else {
        throw new Error(await res.text());
      }
    } catch (err) {
      console.error(err);
      Alert.alert("Error", "Could not submit post");
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.label}>Share your moment</Text>
      <TextInput
        style={styles.input}
        value={content}
        onChangeText={setContent}
        placeholder="What's on your mind?"
        multiline
        numberOfLines={4}
      />

      <TouchableOpacity style={styles.imageButton} onPress={pickImage}>
        <Ionicons name="camera-outline" size={24} color="#D4AF37" />
        <Text style={styles.imageButtonText}>Choose Photo</Text>
      </TouchableOpacity>

      {image && (
        <View style={styles.previewContainer}>
          <Text style={styles.previewLabel}>Preview:</Text>
          <Image source={{ uri: image.uri }} style={styles.previewImage} />
        </View>
      )}

      <TouchableOpacity style={styles.submitButton} onPress={handleSubmit}>
        <Text style={styles.submitText}>📤 Share Post</Text>
      </TouchableOpacity>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    padding: 16,
    backgroundColor: '#fff',
    borderRadius: 12,
    margin: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  label: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#800000',
    marginBottom: 12,
  },
  input: {
    borderWidth: 1,
    borderColor: '#D4AF37',
    borderRadius: 12,
    padding: 16,
    fontSize: 16,
    marginBottom: 16,
    minHeight: 80,
  },
  imageButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#f0f0f0',
    paddingVertical: 12,
    borderRadius: 12,
    marginBottom: 16,
  },
  imageButtonText: {
    color: '#D4AF37',
    fontWeight: 'bold',
    marginLeft: 8,
  },
  previewContainer: {
    marginBottom: 16,
  },
  previewLabel: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#1E3A8A',
    marginBottom: 8,
  },
  previewImage: {
    width: '100%',
    height: 200,
    borderRadius: 8,
  },
  submitButton: {
    backgroundColor: '#50C878',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  submitText: {
    color: '#FFFFFF',
    fontWeight: 'bold',
    fontSize: 16,
  },
});

export default PostForm;