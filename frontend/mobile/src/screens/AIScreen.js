/**
 * AI Assistant Screen for Rajasthan Voice Tour Guide
 * Allows users to ask questions via voice or text and get AI-powered answers
 */

import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert,
  ScrollView,
  Animated,
  Easing,
  ActivityIndicator,
  SafeAreaView,
  StatusBar
} from 'react-native';

// Import services
import speechService from '../services/speechService';
import { apiClient } from '../services/apiClient';

// Import components
import { useTheme } from '../context/ThemeContext';

const AIScreen = ({ navigation }) => {
  // State management
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [isListening, setIsListening] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [error, setError] = useState('');
  
  // Animation refs
  const pulseAnimation = useRef(new Animated.Value(1)).current;
  const bounceAnimation = useRef(new Animated.Value(0)).current;
  
  // Theme context
  const { colors, isDarkMode } = useTheme();
  
  // Initialize speech service
  useEffect(() => {
    // Set up speech service callbacks
    speechService.setOnTranscriptUpdate(setTranscript);
    speechService.setOnError(setError);
    speechService.setOnSpeechStart(() => setIsListening(true));
    speechService.setOnSpeechEnd(() => setIsListening(false));
    
    // Check if speech recognition is available
    checkSpeechAvailability();
    
    // Cleanup on unmount
    return () => {
      speechService.destroy();
    };
  }, []);
  
  // Animation effects
  useEffect(() => {
    if (isListening) {
      startPulseAnimation();
    } else {
      stopPulseAnimation();
    }
  }, [isListening]);
  
  useEffect(() => {
    if (answer) {
      startBounceAnimation();
    }
  }, [answer]);
  
  // Check speech availability
  const checkSpeechAvailability = async () => {
    try {
      const available = await speechService.isSpeechAvailable();
      if (!available) {
        setError('Speech recognition is not available on this device');
      }
    } catch (err) {
      console.warn('Speech availability check failed:', err);
    }
  };
  
  // Animation functions
  const startPulseAnimation = () => {
    Animated.loop(
      Animated.sequence([
        Animated.timing(pulseAnimation, {
          toValue: 1.1,
          duration: 1000,
          easing: Easing.inOut(Easing.ease),
          useNativeDriver: true,
        }),
        Animated.timing(pulseAnimation, {
          toValue: 1,
          duration: 1000,
          easing: Easing.inOut(Easing.ease),
          useNativeDriver: true,
        })
      ])
    ).start();
  };
  
  const stopPulseAnimation = () => {
    pulseAnimation.stopAnimation();
    Animated.timing(pulseAnimation, {
      toValue: 1,
      duration: 300,
      useNativeDriver: true,
    }).start();
  };
  
  const startBounceAnimation = () => {
    Animated.sequence([
      Animated.timing(bounceAnimation, {
        toValue: -10,
        duration: 300,
        easing: Easing.bounce,
        useNativeDriver: true,
      }),
      Animated.timing(bounceAnimation, {
        toValue: 0,
        duration: 300,
        easing: Easing.bounce,
        useNativeDriver: true,
      })
    ]).start();
  };
  
  // Speech handling
  const toggleListening = async () => {
    try {
      if (isListening) {
        await speechService.stopListening();
        setIsListening(false);
        // If we have a transcript, set it as the question
        if (transcript) {
          setQuestion(transcript);
        }
      } else {
        // Clear previous state
        setTranscript('');
        setAnswer('');
        setError('');
        
        await speechService.startListening('en-IN');
        setIsListening(true);
      }
    } catch (err) {
      console.error('Speech error:', err);
      setError(`Speech error: ${err.message}`);
      setIsListening(false);
    }
  };
  
  // Submit question to AI
  const submitQuestion = async () => {
    // Use either the question or transcript
    const query = question.trim() || transcript.trim();
    
    if (!query) {
      Alert.alert('Error', 'Please enter a question or use voice input');
      return;
    }
    
    try {
      setIsProcessing(true);
      setError('');
      setAnswer('');
      
      // Call AI API
      const response = await apiClient.post('/ai/query', {
        question: query,
        context: "Rajasthan's history, culture, and heritage"
      });
      
      const aiAnswer = response.data.answer;
      setAnswer(aiAnswer);
      
      // Auto-speak the answer
      await speakAnswer(aiAnswer);
      
    } catch (err) {
      console.error('AI query error:', err);
      const errorMessage = err.response?.data?.detail || 
                          err.message || 
                          'Failed to get answer from AI';
      setError(errorMessage);
      Alert.alert('Error', errorMessage);
    } finally {
      setIsProcessing(false);
    }
  };
  
  // Speak the answer
  const speakAnswer = async (text) => {
    try {
      setIsSpeaking(true);
      await speechService.speak(text, 'en-IN');
    } catch (err) {
      console.error('TTS error:', err);
      setError(`Text-to-speech error: ${err.message}`);
    } finally {
      setIsSpeaking(false);
    }
  };
  
  // Stop speaking
  const stopSpeaking = async () => {
    try {
      await speechService.stopSpeaking();
      setIsSpeaking(false);
    } catch (err) {
      console.error('Stop speaking error:', err);
    }
  };
  
  // Clear all state
  const clearAll = () => {
    setQuestion('');
    setAnswer('');
    setTranscript('');
    setError('');
  };
  
  // Handle text input submit
  const handleTextSubmit = () => {
    if (question.trim()) {
      submitQuestion();
    }
  };
  
  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      <StatusBar 
        barStyle={isDarkMode ? 'light-content' : 'dark-content'} 
        backgroundColor={colors.primary} 
      />
      
      {/* Header */}
      <View style={[styles.header, { backgroundColor: colors.primary }]}>
        <Text style={styles.headerTitle}>AI Tour Guide</Text>
        <Text style={styles.headerSubtitle}>Ask anything about Rajasthan</Text>
      </View>
      
      <ScrollView 
        style={styles.content}
        contentContainerStyle={styles.contentContainer}
        showsVerticalScrollIndicator={false}
      >
        {/* Voice Input Section */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: colors.text }]}>
            Voice Input
          </Text>
          
          <Animated.View 
            style={[
              styles.voiceButtonContainer,
              { transform: [{ scale: pulseAnimation }] }
            ]}
          >
            <TouchableOpacity
              style={[
                styles.voiceButton,
                {
                  backgroundColor: isListening ? colors.danger : colors.accent,
                  borderColor: isListening ? colors.danger : colors.border,
                }
              ]}
              onPress={toggleListening}
              disabled={isProcessing}
            >
              <Text style={styles.voiceButtonText}>
                {isListening ? '⏹️ Stop Listening' : '🎤 Tap to Speak'}
              </Text>
            </TouchableOpacity>
          </Animated.View>
          
          {/* Transcript display */}
          {(transcript || isListening) && (
            <View style={[styles.transcriptContainer, { backgroundColor: colors.card }]}>
              <Text style={[styles.transcriptLabel, { color: colors.textSecondary }]}>
                {isListening ? 'Listening...' : 'You said:'}
              </Text>
              <Text style={[styles.transcriptText, { color: colors.text }]}>
                {transcript || '...'}
              </Text>
            </View>
          )}
        </View>
        
        {/* Text Input Section */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: colors.text }]}>
            Or Type Your Question
          </Text>
          
          <TextInput
            style={[
              styles.textInput,
              { 
                backgroundColor: colors.card,
                borderColor: colors.border,
                color: colors.text
              }
            ]}
            value={question}
            onChangeText={setQuestion}
            placeholder="e.g., What's the story behind Jodhpur's blue doors?"
            placeholderTextColor={colors.textSecondary}
            multiline
            numberOfLines={3}
            textAlignVertical="top"
            editable={!isProcessing}
            onSubmitEditing={handleTextSubmit}
          />
          
          <View style={styles.buttonRow}>
            <TouchableOpacity
              style={[styles.clearButton, { backgroundColor: colors.secondary }]}
              onPress={clearAll}
              disabled={isProcessing}
            >
              <Text style={styles.clearButtonText}>Clear</Text>
            </TouchableOpacity>
            
            <TouchableOpacity
              style={[
                styles.askButton,
                { 
                  backgroundColor: colors.primary,
                  opacity: (question.trim() || transcript) && !isProcessing ? 1 : 0.5
                }
              ]}
              onPress={submitQuestion}
              disabled={(!question.trim() && !transcript) || isProcessing}
            >
              {isProcessing ? (
                <ActivityIndicator color="#FFFFFF" />
              ) : (
                <Text style={styles.askButtonText}>Ask AI 🤖</Text>
              )}
            </TouchableOpacity>
          </View>
        </View>
        
        {/* Answer Section */}
        {answer && (
          <Animated.View 
            style={[
              styles.section,
              { transform: [{ translateY: bounceAnimation }] }
            ]}
          >
            <Text style={[styles.sectionTitle, { color: colors.text }]}>
              Answer
            </Text>
            
            <View style={[styles.answerContainer, { backgroundColor: colors.card }]}>
              <Text style={[styles.answerText, { color: colors.text }]}>
                {answer}
              </Text>
              
              <TouchableOpacity
                style={styles.speakButton}
                onPress={isSpeaking ? stopSpeaking : () => speakAnswer(answer)}
              >
                <Text style={styles.speakButtonText}>
                  {isSpeaking ? '⏹️ Stop' : '🔊 Listen'}
                </Text>
              </TouchableOpacity>
            </View>
          </Animated.View>
        )}
        
        {/* Error Section */}
        {error ? (
          <View style={styles.section}>
            <View style={[styles.errorContainer, { backgroundColor: colors.dangerLight }]}>
              <Text style={[styles.errorText, { color: colors.danger }]}>
                {error}
              </Text>
            </View>
          </View>
        ) : null}
        
        {/* Sample Questions */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: colors.text }]}>
            Try These Questions
          </Text>
          
          <View style={styles.sampleQuestionsContainer}>
            {[
              "What's the story behind the blue doors of Jodhpur?",
              "Who built Mehrangarh Fort?",
              "When was Umaid Bhawan Palace built?",
              "Why is Jaisalmer Fort called the Golden Fort?"
            ].map((sampleQuestion, index) => (
              <TouchableOpacity
                key={index}
                style={[styles.sampleQuestionButton, { backgroundColor: colors.card }]}
                onPress={() => {
                  setQuestion(sampleQuestion);
                  setAnswer('');
                }}
              >
                <Text style={[styles.sampleQuestionText, { color: colors.textSecondary }]}>
                  {sampleQuestion}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
};

// Styles
const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  header: {
    padding: 20,
    paddingTop: 30,
    alignItems: 'center',
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#FFFFFF',
    marginBottom: 5,
  },
  headerSubtitle: {
    fontSize: 16,
    color: '#FFFFFF',
    opacity: 0.9,
  },
  content: {
    flex: 1,
  },
  contentContainer: {
    padding: 20,
  },
  section: {
    marginBottom: 25,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginBottom: 15,
  },
  voiceButtonContainer: {
    alignItems: 'center',
  },
  voiceButton: {
    width: 200,
    height: 200,
    borderRadius: 100,
    borderWidth: 3,
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 5,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.25,
    shadowRadius: 3.84,
  },
  voiceButtonText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#FFFFFF',
    textAlign: 'center',
  },
  transcriptContainer: {
    marginTop: 20,
    padding: 15,
    borderRadius: 12,
    borderWidth: 1,
  },
  transcriptLabel: {
    fontSize: 14,
    fontWeight: '500',
    marginBottom: 5,
  },
  transcriptText: {
    fontSize: 16,
    lineHeight: 22,
  },
  textInput: {
    borderWidth: 1,
    borderRadius: 12,
    padding: 15,
    fontSize: 16,
    minHeight: 100,
    textAlignVertical: 'top',
  },
  buttonRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: 15,
  },
  clearButton: {
    flex: 1,
    paddingVertical: 15,
    borderRadius: 12,
    alignItems: 'center',
    marginRight: 10,
  },
  clearButtonText: {
    color: '#FFFFFF',
    fontWeight: '600',
    fontSize: 16,
  },
  askButton: {
    flex: 2,
    paddingVertical: 15,
    borderRadius: 12,
    alignItems: 'center',
    marginLeft: 10,
  },
  askButtonText: {
    color: '#FFFFFF',
    fontWeight: '600',
    fontSize: 16,
  },
  answerContainer: {
    padding: 20,
    borderRadius: 12,
    borderWidth: 1,
  },
  answerText: {
    fontSize: 16,
    lineHeight: 24,
    marginBottom: 15,
  },
  speakButton: {
    alignSelf: 'flex-start',
    paddingVertical: 10,
    paddingHorizontal: 20,
    borderRadius: 20,
    backgroundColor: '#1E3A8A',
  },
  speakButtonText: {
    color: '#FFFFFF',
    fontWeight: '600',
  },
  errorContainer: {
    padding: 15,
    borderRadius: 12,
    borderWidth: 1,
  },
  errorText: {
    fontSize: 14,
    textAlign: 'center',
  },
  sampleQuestionsContainer: {
    gap: 10,
  },
  sampleQuestionButton: {
    padding: 15,
    borderRadius: 12,
    borderWidth: 1,
  },
  sampleQuestionText: {
    fontSize: 14,
    lineHeight: 20,
  },
});

export default AIScreen;