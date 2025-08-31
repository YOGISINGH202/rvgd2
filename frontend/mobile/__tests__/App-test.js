/**
 * @format
 */

import 'react-native';
import React from 'react';
import App from '../src/App';

// Note: test renderer must be required after react-native.
import renderer from 'react-test-renderer';

it('renders correctly', () => {
  renderer.create(<App />);
});

// Test navigation structure
import { NavigationContainer } from '@react-navigation/native';
import { render } from '@testing-library/react-native';
import AppNavigator from '../src/navigation/AppNavigator';

it('renders navigation correctly', () => {
  const tree = render(
    <NavigationContainer>
      <AppNavigator />
    </NavigationContainer>
  );
  expect(tree).toBeTruthy();
});