import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Button,
  Chip,
  IconButton,
  Tooltip
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  CalendarToday as CalendarIcon
} from '@mui/icons-material';
import DataTable from '../components/DataTable';
import ModalForm from '../components/ModalForm';
import api from '../services/api';

const EventsCalendar = () => {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [openModal, setOpenModal] = useState(false);
  const [editingEvent, setEditingEvent] = useState(null);
  const [modalLoading, setModalLoading] = useState(false);

  const eventColumns = [
    { field: 'id', headerName: 'ID', width: 90 },
    {
      field: 'title',
      headerName: 'Title',
      width: 200,
      renderCell: (params) => (
        <Tooltip title={params.value}>
          <span>{params.value}</span>
        </Tooltip>
      )
    },
    {
      field: 'category',
      headerName: 'Category',
      width: 150,
      renderCell: (params) => (
        <Chip
          label={params.value}
          size="small"
          color="primary"
        />
      )
    },
    {
      field: 'start_date',
      headerName: 'Start Date',
      width: 150,
      valueFormatter: (params) => {
        return new Date(params.value).toLocaleDateString();
      }
    },
    {
      field: 'end_date',
      headerName: 'End Date',
      width: 150,
      valueFormatter: (params) => {
        return new Date(params.value).toLocaleDateString();
      }
    },
    {
      field: 'location',
      headerName: 'Location',
      width: 200
    },
    {
      field: 'status',
      headerName: 'Status',
      width: 120,
      renderCell: (params) => (
        <Chip
          label={params.value}
          size="small"
          color={params.value === 'active' ? 'success' : 'default'}
        />
      )
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 150,
      renderCell: (params) => (
        <Box>
          <IconButton
            size="small"
            onClick={() => handleEditEvent(params.row)}
          >
            <EditIcon />
          </IconButton>
          <IconButton
            size="small"
            onClick={() => handleDeleteEvent(params.row.id)}
            color="error"
          >
            <DeleteIcon />
          </IconButton>
        </Box>
      )
    }
  ];

  const eventFormFields = [
    { name: 'title', label: 'Title', type: 'text', required: true },
    {
      name: 'category',
      label: 'Category',
      type: 'select',
      options: [
        { value: 'festival', label: 'Festival' },
        { value: 'cultural', label: 'Cultural' },
        { value: 'religious', label: 'Religious' },
        { value: 'market', label: 'Market' },
        { value: 'performance', label: 'Performance' }
      ],
      required: true
    },
    { name: 'description', label: 'Description', type: 'textarea' },
    { name: 'start_date', label: 'Start Date', type: 'date', required: true },
    { name: 'end_date', label: 'End Date', type: 'date', required: true },
    { name: 'location', label: 'Location', type: 'text', required: true },
    { name: 'latitude', label: 'Latitude', type: 'number' },
    { name: 'longitude', label: 'Longitude', type: 'number' },
    {
      name: 'status',
      label: 'Status',
      type: 'select',
      options: [
        { value: 'active', label: 'Active' },
        { value: 'inactive', label: 'Inactive' }
      ],
      defaultValue: 'active'
    }
  ];

  useEffect(() => {
    fetchEvents();
  }, []);

  const fetchEvents = async () => {
    try {
      // Mock data for now
      setTimeout(() => {
        setEvents([
          {
            id: 1,
            title: 'Jaipur Literature Festival',
            category: 'cultural',
            description: 'Annual literary festival featuring authors from around the world',
            start_date: '2024-01-25',
            end_date: '2024-01-29',
            location: 'Diggi Palace, Jaipur',
            latitude: 26.9239,
            longitude: 75.8267,
            status: 'active'
          },
          {
            id: 2,
            title: 'Pushkar Camel Fair',
            category: 'festival',
            description: 'World\'s largest camel fair and cultural festival',
            start_date: '2024-11-10',
            end_date: '2024-11-15',
            location: 'Pushkar, Rajasthan',
            latitude: 26.4907,
            longitude: 74.5531,
            status: 'active'
          }
        ]);
        setLoading(false);
      }, 1000);
    } catch (error) {
      console.error('Error fetching events:', error);
      setLoading(false);
    }
  };

  const handleEditEvent = (event) => {
    setEditingEvent(event);
    setOpenModal(true);
  };

  const handleDeleteEvent = async (eventId) => {
    if (window.confirm('Are you sure you want to delete this event?')) {
      try {
        setEvents(events.filter(event => event.id !== eventId));
      } catch (error) {
        console.error('Error deleting event:', error);
      }
    }
  };

  const handleSubmitEvent = async (eventData) => {
    setModalLoading(true);
    try {
      if (editingEvent) {
        const updatedEvents = events.map(event => 
          event.id === editingEvent.id 
            ? { ...event, ...eventData, id: editingEvent.id }
            : event
        );
        setEvents(updatedEvents);
      } else {
        const newEvent = {
          id: events.length + 1,
          ...eventData
        };
        setEvents([...events, newEvent]);
      }
      setOpenModal(false);
      setEditingEvent(null);
    } catch (error) {
      console.error('Error saving event:', error);
    } finally {
      setModalLoading(false);
    }
  };

  const handleModalClose = () => {
    setOpenModal(false);
    setEditingEvent(null);
  };

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4">
          Events Calendar
        </Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setOpenModal(true)}
          sx={{ backgroundColor: '#d4af37', '&:hover': { backgroundColor: '#c19e5f' } }}
        >
          Add Event
        </Button>
      </Box>

      <DataTable
        rows={events}
        columns={eventColumns}
        loading={loading}
        title="Events Management"
      />

      <ModalForm
        open={openModal}
        onClose={handleModalClose}
        title={editingEvent ? 'Edit Event' : 'Add Event'}
        fields={eventFormFields}
        onSubmit={handleSubmitEvent}
        loading={modalLoading}
        submitText={editingEvent ? "Update Event" : "Create Event"}
      />
    </Box>
  );
};

export default EventsCalendar;
