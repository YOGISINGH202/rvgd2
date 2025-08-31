// frontend/mobile/src/context/ItineraryContext.js
import React, { createContext, useContext, useReducer } from 'react';
import itineraryService from '../services/itineraryService';

const ItineraryContext = createContext();

const itineraryReducer = (state, action) => {
  switch (action.type) {
    case 'SET_ITINERARIES':
      return { ...state, itineraries: action.payload, loading: false };
    case 'SET_CURRENT_ITINERARY':
      return { ...state, currentItinerary: action.payload, loading: false };
    case 'SET_LOADING':
      return { ...state, loading: action.payload };
    case 'SET_ERROR':
      return { ...state, error: action.payload, loading: false };
    case 'ADD_ITINERARY':
      return { 
        ...state, 
        itineraries: [...state.itineraries, action.payload] 
      };
    case 'UPDATE_ITINERARY':
      return {
        ...state,
        itineraries: state.itineraries.map(itinerary =>
          itinerary.id === action.payload.id ? action.payload : itinerary
        ),
        currentItinerary: state.currentItinerary?.id === action.payload.id 
          ? action.payload 
          : state.currentItinerary
      };
    case 'DELETE_ITINERARY':
      return {
        ...state,
        itineraries: state.itineraries.filter(
          itinerary => itinerary.id !== action.payload
        ),
        currentItinerary: state.currentItinerary?.id === action.payload 
          ? null 
          : state.currentItinerary
      };
    default:
      return state;
  }
};

export const ItineraryProvider = ({ children }) => {
  const [state, dispatch] = useReducer(itineraryReducer, {
    itineraries: [],
    currentItinerary: null,
    loading: false,
    error: null
  });

  const value = {
    ...state,
    // Actions
    createItinerary: async (itineraryData) => {
      dispatch({ type: 'SET_LOADING', payload: true });
      try {
        const itinerary = await itineraryService.createItinerary(itineraryData);
        dispatch({ type: 'ADD_ITINERARY', payload: itinerary });
        return itinerary;
      } catch (error) {
        dispatch({ type: 'SET_ERROR', payload: error.message });
        throw error;
      }
    },
    
    fetchItinerary: async (itineraryId) => {
      dispatch({ type: 'SET_LOADING', payload: true });
      try {
        const itinerary = await itineraryService.getItinerary(itineraryId);
        dispatch({ type: 'SET_CURRENT_ITINERARY', payload: itinerary });
        return itinerary;
      } catch (error) {
        dispatch({ type: 'SET_ERROR', payload: error.message });
        throw error;
      }
    },
    
    fetchUserItineraries: async () => {
      dispatch({ type: 'SET_LOADING', payload: true });
      try {
        const itineraries = await itineraryService.getUserItineraries();
        dispatch({ type: 'SET_ITINERARIES', payload: itineraries });
        return itineraries;
      } catch (error) {
        dispatch({ type: 'SET_ERROR', payload: error.message });
        throw error;
      }
    },
    
    updateItinerary: async (itineraryId, itineraryData) => {
      dispatch({ type: 'SET_LOADING', payload: true });
      try {
        const itinerary = await itineraryService.updateItinerary(itineraryId, itineraryData);
        dispatch({ type: 'UPDATE_ITINERARY', payload: itinerary });
        return itinerary;
      } catch (error) {
        dispatch({ type: 'SET_ERROR', payload: error.message });
        throw error;
      }
    },
    
    deleteItinerary: async (itineraryId) => {
      dispatch({ type: 'SET_LOADING', payload: true });
      try {
        await itineraryService.deleteItinerary(itineraryId);
        dispatch({ type: 'DELETE_ITINERARY', payload: itineraryId });
      } catch (error) {
        dispatch({ type: 'SET_ERROR', payload: error.message });
        throw error;
      }
    },
    
    addItemToItinerary: async (itineraryId, itemData) => {
      try {
        const item = await itineraryService.addItineraryItem(itineraryId, itemData);
        // Refresh the itinerary to get updated items
        await value.fetchItinerary(itineraryId);
        return item;
      } catch (error) {
        dispatch({ type: 'SET_ERROR', payload: error.message });
        throw error;
      }
    },
    
    updateItineraryItem: async (itemId, itemData) => {
      try {
        const item = await itineraryService.updateItineraryItem(itemId, itemData);
        // Refresh current itinerary if available
        if (state.currentItinerary) {
          await value.fetchItinerary(state.currentItinerary.id);
        }
        return item;
      } catch (error) {
        dispatch({ type: 'SET_ERROR', payload: error.message });
        throw error;
      }
    },
    
    deleteItineraryItem: async (itemId) => {
      try {
        await itineraryService.deleteItineraryItem(itemId);
        // Refresh current itinerary if available
        if (state.currentItinerary) {
          await value.fetchItinerary(state.currentItinerary.id);
        }
      } catch (error) {
        dispatch({ type: 'SET_ERROR', payload: error.message });
        throw error;
      }
    },
    
    reorderItineraryItems: async (itineraryId, reorderData) => {
      try {
        await itineraryService.reorderItineraryItems(itineraryId, reorderData);
        // Refresh the itinerary to get reordered items
        await value.fetchItinerary(itineraryId);
      } catch (error) {
        dispatch({ type: 'SET_ERROR', payload: error.message });
        throw error;
      }
    }
  };

  return (
    <ItineraryContext.Provider value={value}>
      {children}
    </ItineraryContext.Provider>
  );
};

export const useItinerary = () => {
  const context = useContext(ItineraryContext);
  if (!context) {
    throw new Error('useItinerary must be used within an ItineraryProvider');
  }
  return context;
};
