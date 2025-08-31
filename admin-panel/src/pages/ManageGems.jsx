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
  Diamond as GemIcon,
  CheckCircle as CheckCircleIcon,
  Pending as PendingIcon,
  HighlightOff as HighlightOffIcon
} from '@mui/icons-material';
import DataTable from '../components/DataTable';
import ModalForm from '../components/ModalForm';
import api from '../services/api';

const ManageGems = () => {
  const [gems, setGems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [openModal, setOpenModal] = useState(false);
  const [editingGem, setEditingGem] = useState(null);
  const [modalLoading, setModalLoading] = useState(false);
  const [openReviewModal, setOpenReviewModal] = useState(false);
  const [selectedGem, setSelectedGem] = useState(null);
  const [reviewComment, setReviewComment] = useState('');

  const gemColumns = [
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
      field: 'type',
      headerName: 'Type',
      width: 120,
      renderCell: (params) => (
        <Chip 
          label={params.value} 
          size="small" 
          color={params.value === 'local_secret' ? 'secondary' : 'default'}
        />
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
      field: 'votes',
      headerName: 'Votes',
      width: 100,
      renderCell: (params) => (
        <Box sx={{ display: 'flex', alignItems: 'center' }}>
          <GemIcon sx={{ fontSize: 16, mr: 0.5, color: '#d4af37' }} />
          <span>{params.value}</span>
        </Box>
      )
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
                onClick={() => handleApproveGem(params.row)}
                sx={{ color: 'green', minWidth: 'auto', p: 0.5 }}
              >
                Approve
              </Button>
              <Button
                size="small"
                onClick={() => handleRejectGem(params.row)}
                sx={{ color: 'red', minWidth: 'auto', p: 0.5 }}
              >
                Reject
              </Button>
            </>
          )}
          <IconButton 
            size="small" 
            onClick={() => handleEditGem(params.row)}
          >
            <EditIcon />
          </IconButton>
          <IconButton 
            size="small" 
            onClick={() => handleDeleteGem(params.row.id)}
            color="error"
          >
            <DeleteIcon />
          </IconButton>
        </Box>
      )
    }
  ];

  const gemFormFields = [
    { name: 'title', label: 'Title', type: 'text', required: true },
    {
      name: 'category',
      label: 'Category',
      type: 'select',
      options: [
        { value: 'food', label: 'Food' },
        { value: 'culture', label: 'Culture' },
        { value: 'history', label: 'History' },
        { value: 'nature', label: 'Nature' },
        { value: 'shopping', label: 'Shopping' },
        { value: 'entertainment', label: 'Entertainment' }
      ],
      required: true
    },
    {
      name: 'type',
      label: 'Type',
      type: 'select',
      options: [
        { value: 'tip', label: 'Tip' },
        { value: 'local_secret', label: 'Local Secret' },
        { value: 'hidden_gem', label: 'Hidden Gem' }
      ],
      required: true
    },
    { name: 'content', label: 'Content', type: 'textarea', required: true },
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
    fetchGems();
  }, []);

  const fetchGems = async () => {
    try {
      // Mock data for now
      setTimeout(() => {
        setGems([
          {
            id: 1,
            title: 'Best Lassi in Jaipur',
            category: 'food',
            type: 'local_secret',
            content: 'Try the lassi at Laxmi Misthan Bhandar - it\'s the best in the city!',
            status: 'approved',
            votes: 42,
            submitted_by: 'user1@example.com',
            created_at: '2023-01-15T10:30:00Z'
          },
          {
            id: 2,
            title: 'Hidden Garden Spot',
            category: 'nature',
            type: 'hidden_gem',
            content: 'There\'s a beautiful garden behind the City Palace that most tourists miss',
            status: 'pending',
            votes: 15,
            submitted_by: 'user2@example.com',
            created_at: '2023-02-20T14:15:00Z'
          },
          {
            id: 3,
            title: 'Traditional Puppet Show',
            category: 'culture',
            type: 'tip',
            content: 'Don\'t miss the evening puppet shows at Chokhi Dhani',
            status: 'approved',
            votes: 28,
            submitted_by: 'admin@example.com',
            created_at: '2023-03-10T09:45:00Z'
          }
        ]);
        setLoading(false);
      }, 1000);
    } catch (error) {
      console.error('Error fetching gems:', error);
      setLoading(false);
    }
  };

  const handleEditGem = (gem) => {
    setEditingGem(gem);
    setOpenModal(true);
  };

  const handleDeleteGem = async (gemId) => {
    if (window.confirm('Are you sure you want to delete this gem?')) {
      try {
        setGems(gems.filter(gem => gem.id !== gemId));
      } catch (error) {
        console.error('Error deleting gem:', error);
      }
    }
  };

  const handleApproveGem = async (gem) => {
    try {
      const updatedGems = gems.map(g => 
        g.id === gem.id ? { ...g, status: 'approved' } : g
      );
      setGems(updatedGems);
    } catch (error) {
      console.error('Error approving gem:', error);
    }
  };

  const handleRejectGem = (gem) => {
    setSelectedGem(gem);
    setOpenReviewModal(true);
  };

  const handleSubmitRejection = async () => {
    try {
      const updatedGems = gems.map(g => 
        g.id === selectedGem.id ? { ...g, status: 'rejected' } : g
      );
      setGems(updatedGems);
      setOpenReviewModal(false);
      setReviewComment('');
      setSelectedGem(null);
    } catch (error) {
      console.error('Error rejecting gem:', error);
    }
  };

  const handleSubmitGem = async (gemData) => {
    setModalLoading(true);
    try {
      if (editingGem) {
        const updatedGems = gems.map(gem => 
          gem.id === editingGem.id 
            ? { ...gem, ...gemData, id: editingGem.id }
            : gem
        );
        setGems(updatedGems);
      } else {
        const newGem = {
          id: gems.length + 1,
          ...gemData,
          votes: 0,
          submitted_by: 'admin@example.com',
          created_at: new Date().toISOString()
        };
        setGems([...gems, newGem]);
      }
      setOpenModal(false);
      setEditingGem(null);
    } catch (error) {
      console.error('Error saving gem:', error);
    } finally {
      setModalLoading(false);
    }
  };

  const handleModalClose = () => {
    setOpenModal(false);
    setEditingGem(null);
  };

  const handleReviewModalClose = () => {
    setOpenReviewModal(false);
    setReviewComment('');
    setSelectedGem(null);
  };

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4">
          Manage Gems
        </Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setOpenModal(true)}
          sx={{ backgroundColor: '#d4af37', '&:hover': { backgroundColor: '#c19e5f' } }}
        >
          Add Gem
        </Button>
      </Box>

      <DataTable
        rows={gems}
        columns={gemColumns}
        loading={loading}
        title="Gems Management"
      />

      <ModalForm
        open={openModal}
        onClose={handleModalClose}
        title={editingGem ? 'Edit Gem' : 'Add Gem'}
        fields={gemFormFields}
        onSubmit={handleSubmitGem}
        loading={modalLoading}
        submitText={editingGem ? "Update Gem" : "Create Gem"}
      />

      <Dialog open={openReviewModal} onClose={handleReviewModalClose}>
        <DialogTitle>Reject Gem Submission</DialogTitle>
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

export default ManageGems;
