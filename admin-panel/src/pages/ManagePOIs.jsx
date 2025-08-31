import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Button,
  Chip,
  IconButton,
  Tooltip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  LocationOn as LocationIcon,
  CheckCircle as CheckCircleIcon,
  Pending as PendingIcon,
  HighlightOff as HighlightOffIcon
} from '@mui/icons-material';
import DataTable from '../components/DataTable';
import ModalForm from '../components/ModalForm';
import api from '../services/api';

const ManagePOIs = () => {
  const [pois, setPois] = useState([]);
  const [loading, setLoading] = useState(true);
  const [openModal, setOpenModal] = useState(false);
  const [editingPOI, setEditingPOI] = useState(null);
  const [modalLoading, setModalLoading] = useState(false);
  const [openReviewModal, setOpenReviewModal] = useState(false);
  const [selectedPOI, setSelectedPOI] = useState(null);
  const [reviewComment, setReviewComment] = useState('');

  const poiColumns = [
    { field: 'id', headerName: 'ID', width: 90 },
    { 
      field: 'name', 
      headerName: 'Name', 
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
      field: 'location', 
      headerName: 'Location', 
      width: 200,
      renderCell: (params) => (
        <Box sx={{ display: 'flex', alignItems: 'center' }}>
          <LocationIcon sx={{ fontSize: 16, mr: 0.5 }} />
          <Tooltip title={`${params.row.latitude}, ${params.row.longitude}`}>
            <span>{params.value}</span>
          </Tooltip>
        </Box>
      )
    },
    { 
      field: 'status', 
      headerName: 'Status', 
      width: 120,
      renderCell: (params) => {
        let color = 'default';
        let icon = null;
        
        switch (params.value) {
          case 'approved':
            color = 'success';
            icon = <CheckCircleIcon sx={{ fontSize: 16, mr: 0.5 }} />;
            break;
          case 'pending':
            color = 'warning';
            icon = <PendingIcon sx={{ fontSize: 16, mr: 0.5 }} />;
            break;
          case 'rejected':
            color = 'error';
            icon = <HighlightOffIcon sx={{ fontSize: 16, mr: 0.5 }} />;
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
      field: 'submitted_by', 
      headerName: 'Submitted By', 
      width: 180
    },
    { 
      field: 'created_at', 
      headerName: 'Submitted', 
      width: 180,
      valueFormatter: (params) => {
        return new Date(params.value).toLocaleDateString();
      }
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 200,
      renderCell: (params) => (
        <Box>
          {params.row.status === 'pending' && (
            <>
              <Button
                size="small"
                onClick={() => handleApprovePOI(params.row)}
                sx={{ color: 'green', minWidth: 'auto', p: 0.5 }}
              >
                Approve
              </Button>
              <Button
                size="small"
                onClick={() => handleRejectPOI(params.row)}
                sx={{ color: 'red', minWidth: 'auto', p: 0.5 }}
              >
                Reject
              </Button>
            </>
          )}
          <IconButton 
            size="small" 
            onClick={() => handleEditPOI(params.row)}
          >
            <EditIcon />
          </IconButton>
          <IconButton 
            size="small" 
            onClick={() => handleDeletePOI(params.row.id)}
            color="error"
          >
            <DeleteIcon />
          </IconButton>
        </Box>
      )
    }
  ];

  const poiFormFields = [
    { name: 'name', label: 'Name', type: 'text', required: true },
    { 
      name: 'category', 
      label: 'Category', 
      type: 'select', 
      options: [
        { value: 'historical', label: 'Historical' },
        { value: 'cultural', label: 'Cultural' },
        { value: 'natural', label: 'Natural' },
        { value: 'religious', label: 'Religious' },
        { value: 'museum', label: 'Museum' },
        { value: 'market', label: 'Market' }
      ],
      required: true
    },
    { name: 'description', label: 'Description', type: 'textarea' },
    { name: 'latitude', label: 'Latitude', type: 'number', required: true },
    { name: 'longitude', label: 'Longitude', type: 'number', required: true },
    { name: 'address', label: 'Address', type: 'text' },
    { 
      name: 'status', 
      label: 'Status', 
      type: 'select', 
      options: [
        { value: 'pending', label: 'Pending' },
        { value: 'approved', label: 'Approved' },
        { value: 'rejected', label: 'Rejected' }
      ],
      defaultValue: 'pending'
    }
  ];

  useEffect(() => {
    fetchPOIs();
  }, []);

  const fetchPOIs = async () => {
    try {
      // Mock data for now
      setTimeout(() => {
        setPois([
          {
            id: 1,
            name: 'Amber Fort',
            category: 'historical',
            description: 'Historic fort with stunning architecture',
            latitude: 26.9157,
            longitude: 75.6967,
            address: 'Amer, Jaipur, Rajasthan',
            status: 'approved',
            submitted_by: 'user1@example.com',
            created_at: '2023-01-15T10:30:00Z'
          },
          {
            id: 2,
            name: 'Hawa Mahal',
            category: 'historical',
            description: 'Iconic palace with pink facade',
            latitude: 26.9239,
            longitude: 75.8267,
            address: 'Pink City, Jaipur',
            status: 'pending',
            submitted_by: 'user2@example.com',
            created_at: '2023-02-20T14:15:00Z'
          },
          {
            id: 3,
            name: 'Jantar Mantar',
            category: 'historical',
            description: 'Astronomical instruments built in stone',
            latitude: 26.9245,
            longitude: 75.8251,
            address: 'J.D.A. Market, Jaipur',
            status: 'approved',
            submitted_by: 'admin@example.com',
            created_at: '2023-03-10T09:45:00Z'
          }
        ]);
        setLoading(false);
      }, 1000);
    } catch (error) {
      console.error('Error fetching POIs:', error);
      setLoading(false);
    }
  };

  const handleEditPOI = (poi) => {
    setEditingPOI(poi);
    setOpenModal(true);
  };

  const handleDeletePOI = async (poiId) => {
    if (window.confirm('Are you sure you want to delete this POI?')) {
      try {
        setPois(pois.filter(poi => poi.id !== poiId));
      } catch (error) {
        console.error('Error deleting POI:', error);
      }
    }
  };

  const handleApprovePOI = async (poi) => {
    try {
      const updatedPOIs = pois.map(p => 
        p.id === poi.id ? { ...p, status: 'approved' } : p
      );
      setPois(updatedPOIs);
    } catch (error) {
      console.error('Error approving POI:', error);
    }
  };

  const handleRejectPOI = (poi) => {
    setSelectedPOI(poi);
    setOpenReviewModal(true);
  };

  const handleSubmitRejection = async () => {
    try {
      const updatedPOIs = pois.map(p => 
        p.id === selectedPOI.id ? { ...p, status: 'rejected' } : p
      );
      setPois(updatedPOIs);
      setOpenReviewModal(false);
      setReviewComment('');
      setSelectedPOI(null);
    } catch (error) {
      console.error('Error rejecting POI:', error);
    }
  };

  const handleSubmitPOI = async (poiData) => {
    setModalLoading(true);
    try {
      if (editingPOI) {
        const updatedPOIs = pois.map(poi => 
          poi.id === editingPOI.id 
            ? { ...poi, ...poiData, id: editingPOI.id }
            : poi
        );
        setPois(updatedPOIs);
      } else {
        const newPOI = {
          id: pois.length + 1,
          ...poiData,
          submitted_by: 'admin@example.com',
          created_at: new Date().toISOString()
        };
        setPois([...pois, newPOI]);
      }
      setOpenModal(false);
      setEditingPOI(null);
    } catch (error) {
      console.error('Error saving POI:', error);
    } finally {
      setModalLoading(false);
    }
  };

  const handleModalClose = () => {
    setOpenModal(false);
    setEditingPOI(null);
  };

  const handleReviewModalClose = () => {
    setOpenReviewModal(false);
    setReviewComment('');
    setSelectedPOI(null);
  };

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4">
          Manage Points of Interest
        </Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setOpenModal(true)}
          sx={{ backgroundColor: '#d4af37', '&:hover': { backgroundColor: '#c19e5f' } }}
        >
          Add POI
        </Button>
      </Box>

      <DataTable
        rows={pois}
        columns={poiColumns}
        loading={loading}
        title="Points of Interest Management"
      />

      <ModalForm
        open={openModal}
        onClose={handleModalClose}
        title={editingPOI ? 'Edit POI' : 'Add POI'}
        fields={poiFormFields}
        onSubmit={handleSubmitPOI}
        loading={modalLoading}
        submitText={editingPOI ? "Update POI" : "Create POI"}
      />

      <Dialog open={openReviewModal} onClose={handleReviewModalClose}>
        <DialogTitle>Reject POI Submission</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Rejection Reason (Optional)"
            fullWidth
            multiline
            rows={4}
            value={reviewComment}
            onChange={(e) => setReviewComment(e.target.value)}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={handleReviewModalClose}>Cancel</Button>
          <Button 
            onClick={handleSubmitRejection} 
            variant="contained"
            sx={{ backgroundColor: '#d4af37', '&:hover': { backgroundColor: '#c19e5f' } }}
          >
            Reject
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};