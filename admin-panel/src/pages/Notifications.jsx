import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Button,
  Chip,
  IconButton,
  Tooltip,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TextField
} from '@mui/material';
import {
  Send as SendIcon,
  Delete as DeleteIcon,
  Email as EmailIcon,
  Sms as SmsIcon,
  Notifications as PushIcon
} from '@mui/icons-material';
import DataTable from '../components/DataTable';
import ModalForm from '../components/ModalForm';

const Notifications = () => {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [openModal, setOpenModal] = useState(false);
  const [modalLoading, setModalLoading] = useState(false);
  const [filter, setFilter] = useState('all');

  const notificationColumns = [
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
      field: 'message', 
      headerName: 'Message', 
      width: 300,
      renderCell: (params) => (
        <Tooltip title={params.value}>
          <span>{params.value}</span>
        </Tooltip>
      )
    },
    {
      field: 'type', 
      headerName: 'Type', 
      width: 120,
      renderCell: (params) => {
        let icon = null;
        let color = 'default';
        
        switch (params.value) {
          case 'email':
            icon = <EmailIcon sx={{ fontSize: 16, mr: 0.5 }} />;
            color = 'primary';
            break;
          case 'sms':
            icon = <SmsIcon sx={{ fontSize: 16, mr: 0.5 }} />;
            color = 'secondary';
            break;
          case 'push':
            icon = <PushIcon sx={{ fontSize: 16, mr: 0.5 }} />;
            color = 'warning';
            break;
          default:
            break;
        }
        
        return (
          <Chip 
            label={params.value} 
            size="small" 
            color={color}
            icon={icon}
          />
        );
      }
    },
    {
      field: 'recipient_count', 
      headerName: 'Recipients', 
      width: 120
    },
    {
      field: 'status', 
      headerName: 'Status', 
      width: 120,
      renderCell: (params) => (
        <Chip 
          label={params.value} 
          size="small" 
          color={params.value === 'sent' ? 'success' : 'warning'}
        />
      )
    },
    {
      field: 'created_at', 
      headerName: 'Sent At', 
      width: 180,
      valueFormatter: (params) => {
        return new Date(params.value).toLocaleString();
      }
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 100,
      renderCell: (params) => (
        <IconButton 
          size="small" 
          onClick={() => handleDeleteNotification(params.row.id)}
          color="error"
        >
          <DeleteIcon />
        </IconButton>
      )
    }
  ];

  const notificationFormFields = [
    { name: 'title', label: 'Title', type: 'text', required: true },
    { name: 'message', label: 'Message', type: 'textarea', required: true },
    {
      name: 'type', 
      label: 'Type', 
      type: 'select', 
      options: [
        { value: 'email', label: 'Email' },
        { value: 'sms', label: 'SMS' },
        { value: 'push', label: 'Push Notification' }
      ],
      required: true
    },
    {
      name: 'target', 
      label: 'Target Audience', 
      type: 'select', 
      options: [
        { value: 'all', label: 'All Users' },
        { value: 'active', label: 'Active Users' },
        { value: 'inactive', label: 'Inactive Users' }
      ],
      required: true
    }
  ];

  useEffect(() => {
    fetchNotifications();
  }, []);

  const fetchNotifications = async () => {
    try {
      // Mock data for now
      setTimeout(() => {
        setNotifications([
          {
            id: 1,
            title: 'New Feature Available',
            message: 'We\'ve added new voice guides to popular attractions!',
            type: 'push',
            target: 'all',
            recipient_count: 1247,
            status: 'sent',
            created_at: '2023-06-15T10:30:00Z'
          },
          {
            id: 2,
            title: 'Festival Reminder',
            message: 'Don\'t forget the Jaipur Literature Festival starts tomorrow!',
            type: 'email',
            target: 'active',
            recipient_count: 892,
            status: 'sent',
            created_at: '2023-06-10T14:15:00Z'
          }
        ]);
        setLoading(false);
      }, 1000);
    } catch (error) {
      console.error('Error fetching notifications:', error);
      setLoading(false);
    }
  };

  const handleDeleteNotification = async (notificationId) => {
    if (window.confirm('Are you sure you want to delete this notification?')) {
      try {
        setNotifications(notifications.filter(notification => notification.id !== notificationId));
      } catch (error) {
        console.error('Error deleting notification:', error);
      }
    }
  };

  const handleSubmitNotification = async (notificationData) => {
    setModalLoading(true);
    try {
      const newNotification = {
        id: notifications.length + 1,
        ...notificationData,
        recipient_count: notificationData.target === 'all' ? 1247 : 892,
        status: 'sent',
        created_at: new Date().toISOString()
      };
      setNotifications([newNotification, ...notifications]);
      setOpenModal(false);
    } catch (error) {
      console.error('Error sending notification:', error);
    } finally {
      setModalLoading(false);
    }
  };

  const handleModalClose = () => {
    setOpenModal(false);
  };

  const filteredNotifications = filter === 'all' 
    ? notifications 
    : notifications.filter(n => n.type === filter);

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4">
          Notifications
        </Typography>
        <Button
          variant="contained"
          startIcon={<SendIcon />}
          onClick={() => setOpenModal(true)}
          sx={{ backgroundColor: '#d4af37', '&:hover': { backgroundColor: '#c19e5f' } }}
        >
          Send Notification
        </Button>
      </Box>

      <Box sx={{ display: 'flex', alignItems: 'center', mb: 3, gap: 2 }}>
        <FormControl sx={{ minWidth: 120 }}>
          <InputLabel>Filter by Type</InputLabel>
          <Select
            value={filter}
            label="Filter by Type"
            onChange={(e) => setFilter(e.target.value)}
          >
            <MenuItem value="all">All Types</MenuItem>
            <MenuItem value="email">Email</MenuItem>
            <MenuItem value="sms">SMS</MenuItem>
            <MenuItem value="push">Push</MenuItem>
          </Select>
        </FormControl>
      </Box>

      <DataTable
        rows={filteredNotifications}
        columns={notificationColumns}
        loading={loading}
        title="Notification History"
      />

      <ModalForm
        open={openModal}
        onClose={handleModalClose}
        title="Send Notification"
        fields={notificationFormFields}
        onSubmit={handleSubmitNotification}
        loading={modalLoading}
        submitText="Send Notification"
      />
    </Box>
  );
};

export default Notifications;
