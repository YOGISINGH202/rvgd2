// frontend/mobile/src/hooks/useLocation.js
import { useState, useEffect } from 'react';
import Geolocation from '@react-native-community/geolocation';

export const useLocation = () => {
  const [location, setLocation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const getLocation = async () => {
    setLoading(true);
    setError(null);
    
    try {
      Geolocation.getCurrentPosition(
        (position) => {
          const { latitude, longitude } = position.coords;
          setLocation({ latitude, longitude });
          setLoading(false);
        },
        (error) => {
          setError(error.message);
          setLoading(false);
          // Set default location for development
          setLocation({ latitude: 26.9124, longitude: 75.7873 }); // Jaipur coordinates
        },
        { enableHighAccuracy: true, timeout: 15000, maximumAge: 10000 }
      );
    } catch (err) {
      setError(err.message);
      setLoading(false);
      // Set default location for development
      setLocation({ latitude: 26.9124, longitude: 75.7873 }); // Jaipur coordinates
    }
  };

  return { location, loading, error, getLocation };
};