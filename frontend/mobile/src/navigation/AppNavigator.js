import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';

// Import screens
import HomeScreen from '../screens/HomeScreen';
import ExploreScreen from '../screens/ExploreScreen';
import SocialFeedScreen from '../screens/SocialFeedScreen';
import HelpScreen from '../screens/HelpScreen';
import ProfileScreen from '../screens/ProfileScreen';
import AttractionDetailScreen from '../screens/AttractionDetailScreen';
import GuideDetailScreen from '../screens/GuideDetailScreen';
import BookingDetailScreen from '../screens/BookingDetailScreen';
import GuideBookingScreen from '../screens/GuideBookingScreen';
import AIScreen from '../screens/AIScreen';
import SafetyScreen from '../screens/SafetyScreen';
import ItineraryPlannerScreen from '../screens/ItineraryPlannerScreen';
import CreatePostScreen from '../screens/CreatePostScreen';
import CommentsScreen from '../screens/CommentsScreen';

// Import navigation components
import BottomTabNavigator from './BottomTabNavigator';

// Create stack navigator
const Stack = createNativeStackNavigator();

const AppNavigator = () => {
  return (
    <NavigationContainer>
      <Stack.Navigator
        initialRouteName="MainTabs"
        screenOptions={{
          headerShown: true,
          headerStyle: {
            backgroundColor: '#1E3A8A',
          },
          headerTintColor: '#FFFFFF',
          headerTitleStyle: {
            fontWeight: 'bold',
          },
        }}
      >
        {/* Main Tab Screens */}
        <Stack.Screen 
          name="MainTabs" 
          component={BottomTabNavigator}
          options={{ headerShown: false }}
        />
        
        {/* Detail Screens */}
        <Stack.Screen 
          name="AttractionDetail" 
          component={AttractionDetailScreen}
          options={{ 
            title: 'Attraction Details',
            headerBackTitleVisible: false
          }}
        />
        
        <Stack.Screen 
          name="ItineraryPlanner" 
          component={ItineraryPlannerScreen}
          options={{ 
            title: 'Plan Your Trip',
            headerBackTitleVisible: false
          }}
        />
        
        <Stack.Screen 
          name="GuideBooking" 
          component={GuideBookingScreen}
          options={{ 
            title: 'Book a Guide',
            headerBackTitleVisible: false
          }}
        />

        <Stack.Screen 
          name="GuideDetail" 
          component={GuideDetailScreen} 
          options={{ title: 'Guide Details' }} 
        />

        <Stack.Screen 
          name="BookingDetail" 
          component={BookingDetailScreen} 
          options={{ title: 'Booking Details' }} 
        />
        
        {/* AI Screen */}
        <Stack.Screen 
          name="AI" 
          component={AIScreen}
          options={{ 
            title: 'AI Tour Guide',
            headerBackTitleVisible: false
          }}
        />
        
        {/* Other Screens */}
        <Stack.Screen 
          name="Help" 
          component={HelpScreen}
          options={{ 
            title: 'Help & Support',
            headerBackTitleVisible: false
          }}
        />
        
        <Stack.Screen 
          name="Safety" 
          component={SafetyScreen}
          options={{ 
            title: 'Safety & Emergency',
            headerBackTitleVisible: false
          }}
        />
        
        <Stack.Screen 
          name="Profile" 
          component={ProfileScreen}
          options={{ 
            title: 'My Profile',
            headerBackTitleVisible: false
          }}
        />
        <Stack.Screen 
          name="CreatePost" 
          component={CreatePostScreen} 
          options={{ title: 'Create Post' }}
        />
      <Stack.Screen 
          name="Comments" 
          component={CommentsScreen} 
          options={{ headerShown: false }}
        />
      </Stack.Navigator>
    </NavigationContainer>
  );
};

export default AppNavigator;