/**
 * Speech Service for Rajasthan Voice Tour Guide
 * Handles Speech-to-Text and Text-to-Speech functionality
 */

import Voice from '@react-native-voice/voice';
import Tts from 'react-native-tts';
import { Platform } from 'react-native';

class SpeechService {
  constructor() {
    this.isInitialized = false;
    this.currentTranscript = '';
    this.onTranscriptUpdate = null;
    this.onError = null;
    this.onSpeechStart = null;
    this.onSpeechEnd = null;
    
    // Bind event handlers
    this._setupVoiceListeners();
    this._setupTts();
  }

  /**
   * Setup voice recognition listeners
   * @private
   */
  _setupVoiceListeners() {
    try {
      Voice.onSpeechStart = (e) => {
        console.log('Speech started', e);
        if (this.onSpeechStart) {
          this.onSpeechStart(e);
        }
      };

      Voice.onSpeechEnd = (e) => {
        console.log('Speech ended', e);
        if (this.onSpeechEnd) {
          this.onSpeechEnd(e);
        }
      };

      Voice.onSpeechResults = (e) => {
        console.log('Speech results', e);
        this.currentTranscript = e.value[0] || '';
        if (this.onTranscriptUpdate) {
          this.onTranscriptUpdate(this.currentTranscript);
        }
      };

      Voice.onSpeechPartialResults = (e) => {
        console.log('Partial results', e);
        if (e.value && e.value.length > 0) {
          this.currentTranscript = e.value[0];
          if (this.onTranscriptUpdate) {
            this.onTranscriptUpdate(this.currentTranscript);
          }
        }
      };

      Voice.onSpeechError = (e) => {
        console.error('Speech error', e);
        if (this.onError) {
          this.onError(e.error?.message || 'Speech recognition error');
        }
      };

      this.isInitialized = true;
      console.log('Voice service initialized successfully');
      
    } catch (error) {
      console.error('Failed to setup voice listeners:', error);
      this.isInitialized = false;
    }
  }

  /**
   * Setup Text-to-Speech
   * @private
   */
  _setupTts() {
    try {
      // Set default TTS options
      Tts.setDefaultLanguage('en-IN');
      Tts.setDefaultRate(0.5);
      Tts.setDefaultPitch(1.0);
      
      // Set up TTS event listeners
      Tts.addEventListener('tts-start', (event) => {
        console.log('TTS started', event);
      });
      
      Tts.addEventListener('tts-finish', (event) => {
        console.log('TTS finished', event);
      });
      
      Tts.addEventListener('tts-cancel', (event) => {
        console.log('TTS cancelled', event);
      });
      
      console.log('TTS service initialized successfully');
      
    } catch (error) {
      console.error('Failed to setup TTS:', error);
    }
  }

  /**
   * Start speech recognition
   * @param {string} locale - Language locale (e.g., 'en-IN', 'hi-IN')
   * @returns {Promise<boolean>} - Success status
   */
  async startListening(locale = 'en-IN') {
    if (!this.isInitialized) {
      throw new Error('Speech service not initialized');
    }

    try {
      // Stop any ongoing recognition
      await this.stopListening();
      
      // Start new recognition
      await Voice.start(locale);
      console.log(`Started listening with locale: ${locale}`);
      return true;
      
    } catch (error) {
      console.error('Failed to start listening:', error);
      throw new Error(`Failed to start speech recognition: ${error.message}`);
    }
  }

  /**
   * Stop speech recognition
   * @returns {Promise<boolean>} - Success status
   */
  async stopListening() {
    try {
      await Voice.stop();
      console.log('Stopped listening');
      return true;
    } catch (error) {
      console.warn('Failed to stop listening:', error);
      return false;
    }
  }

  /**
   * Cancel speech recognition
   * @returns {Promise<boolean>} - Success status
   */
  async cancelListening() {
    try {
      await Voice.cancel();
      this.currentTranscript = '';
      console.log('Cancelled listening');
      return true;
    } catch (error) {
      console.warn('Failed to cancel listening:', error);
      return false;
    }
  }

  /**
   * Get current transcript
   * @returns {string} - Current recognized text
   */
  getCurrentTranscript() {
    return this.currentTranscript;
  }

  /**
   * Clear current transcript
   */
  clearTranscript() {
    this.currentTranscript = '';
  }

  /**
   * Speak text using TTS
   * @param {string} text - Text to speak
   * @param {string} locale - Language locale
   * @returns {Promise<void>}
   */
  async speak(text, locale = 'en-IN') {
    if (!text || text.trim().length === 0) {
      throw new Error('Text cannot be empty');
    }

    try {
      // Set language if different
      if (locale !== 'en-IN') {
        await Tts.setDucking(true);
        await Tts.setDefaultLanguage(locale);
      }
      
      // Speak the text
      await Tts.speak(text);
      console.log(`Speaking: ${text}`);
      
    } catch (error) {
      console.error('Failed to speak text:', error);
      throw new Error(`Failed to speak text: ${error.message}`);
    }
  }

  /**
   * Stop current TTS
   * @returns {Promise<void>}
   */
  async stopSpeaking() {
    try {
      await Tts.stop();
      console.log('Stopped speaking');
    } catch (error) {
      console.warn('Failed to stop speaking:', error);
    }
  }

  /**
   * Check if speech recognition is available
   * @returns {Promise<boolean>} - Availability status
   */
  async isSpeechAvailable() {
    try {
      const isAvailable = await Voice.isAvailable();
      console.log('Speech recognition available:', isAvailable);
      return isAvailable;
    } catch (error) {
      console.warn('Speech recognition check failed:', error);
      return false;
    }
  }

  /**
   * Set callback for transcript updates
   * @param {function} callback - Function to call when transcript updates
   */
  setOnTranscriptUpdate(callback) {
    this.onTranscriptUpdate = callback;
  }

  /**
   * Set callback for speech errors
   * @param {function} callback - Function to call when errors occur
   */
  setOnError(callback) {
    this.onError = callback;
  }

  /**
   * Set callback for speech start
   * @param {function} callback - Function to call when speech starts
   */
  setOnSpeechStart(callback) {
    this.onSpeechStart = callback;
  }

  /**
   * Set callback for speech end
   * @param {function} callback - Function to call when speech ends
   */
  setOnSpeechEnd(callback) {
    this.onSpeechEnd = callback;
  }

  /**
   * Cleanup resources
   */
  async destroy() {
    try {
      await Voice.destroy();
      console.log('Voice service destroyed');
    } catch (error) {
      console.warn('Failed to destroy voice service:', error);
    }
  }
}

// Create singleton instance
const speechService = new SpeechService();

// Export for use in components
export default speechService;

// Export individual methods for convenience
export const {
  startListening,
  stopListening,
  cancelListening,
  getCurrentTranscript,
  clearTranscript,
  speak,
  stopSpeaking,
  isSpeechAvailable,
  setOnTranscriptUpdate,
  setOnError,
  setOnSpeechStart,
  setOnSpeechEnd,
  destroy
} = speechService;