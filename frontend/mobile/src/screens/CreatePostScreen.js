// frontend/mobile/src/screens/CreatePostScreen.js
import React from 'react';
import { View, StyleSheet } from 'react-native';
import CreatePostForm from '../components/CreatePostForm';

const CreatePostScreen = ({ route, navigation }) => {
  const { gem } = route.params;

  const handlePostCreated = (newPost) => {
    // Navigate back to gem posts screen and refresh
    navigation.navigate('GemPosts', { gem, refresh: true });
  };

  const handleCancel = () => {
    navigation.goBack();
  };

  return (
    <View style={styles.container}>
      <CreatePostForm 
        gem={gem}
        onSubmit={handlePostCreated}
        onCancel={handleCancel}
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
});

export default CreatePostScreen;
