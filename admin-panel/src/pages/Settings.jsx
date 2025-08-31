import React, { useState } from 'react';
import {
  Box,
  Typography,
  Button,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Switch,
  FormControlLabel,
  Paper,
  Divider,
  Chip
} from '@mui/material';
import { Save as SaveIcon } from '@mui/icons-material';

const Settings = () => {
  const [settings, setSettings] = useState({
    siteName: 'Rajasthan Voice Tour Guide',
    adminEmail: 'admin@rajasthanvoice.com',
    maintenanceMode: false,
    maxFileSize: 10,
    defaultLanguage: 'en',
    timezone: 'Asia/Kolkata',
    allowUserRegistrations: true,
    emailNotifications: true,
    smsNotifications: true
  });

  const [saving, setSaving] = useState(false);

  const handleChange = (name, value) => {
    setSettings(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      alert('Settings saved successfully!');
    } catch (error) {
      console.error('Error saving settings:', error);
      alert('Error saving settings');
    } finally {
      setSaving(false);
    }
  };

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Typography variant="h4" sx={{ mb: 3 }}>
        System Settings
      </Typography>

      <Paper sx={{ p: 3 }}>
        <Typography variant="h6" sx={{ mb: 2 }}>
          General Settings
        </Typography>
        
        <TextField
          fullWidth
          label="Site Name"
          value={settings.siteName}
          onChange={(e) => handleChange('siteName', e.target.value)}
          margin="normal"
        />
        
        <TextField
          fullWidth
          label="Admin Email"
          type="email"
          value={settings.adminEmail}
          onChange={(e) => handleChange('adminEmail', e.target.value)}
          margin="normal"
        />
        
        <FormControl fullWidth margin="normal">
          <InputLabel>Default Language</InputLabel>
          <Select
            value={settings.defaultLanguage}
            label="Default Language"
            onChange={(e) => handleChange('defaultLanguage', e.target.value)}
          >
            <MenuItem value="en">English</MenuItem>
            <MenuItem value="hi">Hindi</MenuItem>
            <MenuItem value="raj">Rajasthani</MenuItem>
          </Select>
        </FormControl>
        
        <FormControl fullWidth margin="normal">
          <InputLabel>Timezone</InputLabel>
          <Select
            value={settings.timezone}
            label="Timezone"
            onChange={(e) => handleChange('timezone', e.target.value)}
          >
            <MenuItem value="Asia/Kolkata">India (IST)</MenuItem>
            <MenuItem value="UTC">UTC</MenuItem>
            <MenuItem value="America/New_York">New York (EST)</MenuItem>
          </Select>
        </FormControl>
        
        <TextField
          fullWidth
          label="Max File Size (MB)"
          type="number"
          value={settings.maxFileSize}
          onChange={(e) => handleChange('maxFileSize', parseInt(e.target.value))}
          margin="normal"
        />
        
        <FormControlLabel
          control={
            <Switch
              checked={settings.maintenanceMode}
              onChange={(e) => handleChange('maintenanceMode', e.target.checked)}
              color="primary"
            />
          }
          label="Maintenance Mode"
          sx={{ mt: 2 }}
        />
        
        <Divider sx={{ my: 3 }} />
        
        <Typography variant="h6" sx={{ mb: 2 }}>
          User Management
        </Typography>
        
        <FormControlLabel
          control={
            <Switch
              checked={settings.allowUserRegistrations}
              onChange={(e) => handleChange('allowUserRegistrations', e.target.checked)}
              color="primary"
            />
          }
          label="Allow User Registrations"
        />
        
        <Divider sx={{ my: 3 }} />
        
        <Typography variant="h6" sx={{ mb: 2 }}>
          Notifications
        </Typography>
        
        <FormControlLabel
          control={
            <Switch
              checked={settings.emailNotifications}
              onChange={(e) => handleChange('emailNotifications', e.target.checked)}
              color="primary"
            />
          }
          label="Enable Email Notifications"
        />
        
        <FormControlLabel
          control={
            <Switch
              checked={settings.smsNotifications}
              onChange={(e) => handleChange('smsNotifications', e.target.checked)}
              color="primary"
            />
          }
          label="Enable SMS Notifications"
        />
        
        <Box sx={{ mt: 3 }}>
          <Button
            variant="contained"
            startIcon={<SaveIcon />}
            onClick={handleSave}
            disabled={saving}
            sx={{ backgroundColor: '#d4af37', '&:hover': { backgroundColor: '#c19e5f' } }}
          >
            {saving ? 'Saving...' : 'Save Settings'}
          </Button>
        </Box>
      </Paper>
      
      <Paper sx={{ p: 3, mt: 3 }}>
        <Typography variant="h6" sx={{ mb: 2 }}>
          System Information
        </Typography>
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
          <Chip label="Version: 1.0.0" />
          <Chip label="Build: 2024.01.15" />
          <Chip label="Status: Operational" color="success" />
          <Chip label="Last Backup: 2 hours ago" />
        </Box>
      </Paper>
    </Box>
  );
};