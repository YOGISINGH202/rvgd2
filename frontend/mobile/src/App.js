// frontend/mobile/src/App.js
import React from 'react';
import { ItineraryProvider } from './context/ItineraryContext';
// ... other imports

export default function App() {
  return (
    <ItineraryProvider>
      {/* Your existing navigation setup */}
    </ItineraryProvider>
  );
}
