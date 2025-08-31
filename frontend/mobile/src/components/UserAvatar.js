// mobile/src/components/UserAvatar.js
import React from 'react';
import { View, Text, StyleSheet, Image } from 'react-native';

const UserAvatar = ({ user, size = 40 }) => {
  const initials = user?.full_name 
    ? user.full_name.split(' ').map(n => n[0]).join('').toUpperCase()
    : 'U';

  return (
    <View style={[styles.container, { width: size, height: size, borderRadius: size/2 }]}>
      {user?.profile_picture_url ? (
        <Image 
          source={{ uri: user.profile_picture_url }} 
          style={[styles.image, { width: size, height: size, borderRadius: size/2 }]}
        />
      ) : (
        <Text style={[styles.initials, { fontSize: size/2 }]}>{initials}</Text>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    backgroundColor: '#D4AF37',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 8,
  },
  image: {
    resizeMode: 'cover',
  },
  initials: {
    color: '#FFFFFF',
    fontWeight: 'bold',
  },
});

export default UserAvatar;
