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
  Block as BlockIcon,
  CheckCircle as CheckCircleIcon
} from '@mui/icons-material';
import DataTable from '../components/DataTable';
import ModalForm from '../components/ModalForm';
import api from '../services/api';

const ManageUsers = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [openModal, setOpenModal] = useState(false);
  const [editingUser, setEditingUser] = useState(null);
  const [modalLoading, setModalLoading] = useState(false);

  const userColumns = [
    { field: 'id', headerName: 'ID', width: 90 },
    { 
      field: 'email', 
      headerName: 'Email', 
      width: 250,
      renderCell: (params) => (
        <Tooltip title={params.value}>
          <span>{params.value}</span>
        </Tooltip>
      )
    },
    { 
      field: 'full_name', 
      headerName: 'Full Name', 
      width: 200,
      renderCell: (params) => (
        <Tooltip title={params.value}>
          <span>{params.value || 'N/A'}</span>
        </Tooltip>
      )
    },
    { 
      field: 'role', 
      headerName: 'Role', 
      width: 120,
      renderCell: (params) => (
        <Chip 
          label={params.value} 
          size="small" 
          color={params.value === 'admin' ? 'primary' : 'default'}
        />
      )
    },
    { 
      field: 'is_active', 
      headerName: 'Status', 
      width: 120,
      renderCell: (params) => (
        <Chip 
          label={params.value ? 'Active' : 'Inactive'} 
          size="small" 
          color={params.value ? 'success' : 'error'}
        />
      )
    },
    { 
      field: 'created_at', 
      headerName: 'Joined', 
      width: 180,
      valueFormatter: (params) => {
        return new Date(params.value).toLocaleDateString();
      }
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 150,
      renderCell: (params) => (
        <Box>
          <IconButton 
            size="small" 
            onClick={() => handleEditUser(params.row)}
          >
            <EditIcon />
          </IconButton>
          <IconButton 
            size="small" 
            onClick={() => handleDeleteUser(params.row.id)}
            color="error"
          >
            <DeleteIcon />
          </IconButton>
        </Box>
      )
    }
  ];

  const userFormFields = [
    { name: 'email', label: 'Email', type: 'email', required: true },
    { name: 'full_name', label: 'Full Name', type: 'text' },
    { 
      name: 'role', 
      label: 'Role', 
      type: 'select', 
      options: [
        { value: 'user', label: 'User' },
        { value: 'admin', label: 'Admin' }
      ],
      defaultValue: 'user'
    },
    { 
      name: 'is_active', 
      label: 'Active', 
      type: 'switch',
      defaultValue: true
    }
  ];

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      // Mock data for now
      setTimeout(() => {
        setUsers([
          {
            id: 1,
            email: 'admin@example.com',
            full_name: 'Admin User',
            role: 'admin',
            is_active: true,
            created_at: '2023-01-15T10:30:00Z'
          },
          {
            id: 2,
            email: 'user1@example.com',
            full_name: 'Rajesh Sharma',
            role: 'user',
            is_active: true,
            created_at: '2023-02-20T14:15:00Z'
          },
          {
            id: 3,
            email: 'user2@example.com',
            full_name: 'Priya Patel',
            role: 'user',
            is_active: false,
            created_at: '2023-03-10T09:45:00Z'
          }
        ]);
        setLoading(false);
      }, 1000);
    } catch (error) {
      console.error('Error fetching users:', error);
      setLoading(false);
    }
  };

  const handleEditUser = (user) => {
    setEditingUser(user);
    setOpenModal(true);
  };

  const handleDeleteUser = async (userId) => {
    if (window.confirm('Are you sure you want to delete this user?')) {
      try {
        // In a real implementation, you would call your API
        setUsers(users.filter(user => user.id !== userId));
      } catch (error) {
        console.error('Error deleting user:', error);
      }
    }
  };

  const handleSubmitUser = async (userData) => {
    setModalLoading(true);
    try {
      if (editingUser) {
        // Update existing user
        const updatedUsers = users.map(user => 
          user.id === editingUser.id 
            ? { ...user, ...userData, id: editingUser.id }
            : user
        );
        setUsers(updatedUsers);
      } else {
        // Create new user
        const newUser = {
          id: users.length + 1,
          ...userData,
          created_at: new Date().toISOString()
        };
        setUsers([...users, newUser]);
      }
      setOpenModal(false);
      setEditingUser(null);
    } catch (error) {
      console.error('Error saving user:', error);
    } finally {
      setModalLoading(false);
    }
  };

  const handleModalClose = () => {
    setOpenModal(false);
    setEditingUser(null);
  };

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4">
          Manage Users
        </Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setOpenModal(true)}
          sx={{ backgroundColor: '#d4af37', '&:hover': { backgroundColor: '#c19e5f' } }}
        >
          Add User
        </Button>
      </Box>

      <DataTable
        rows={users}
        columns={userColumns}
        loading={loading}
        title="User Management"
      />

      <ModalForm
        open={openModal}
        onClose={handleModalClose}
        title={editingUser ? 'Edit User' : 'Add User'}
        fields={userFormFields}
        onSubmit={handleSubmitUser}
        loading={modalLoading}
        submitText={editingUser ? "Update User" : "Create User"}
      />
    </Box>
  );
};