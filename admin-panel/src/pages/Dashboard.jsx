import React, { useState, useEffect } from 'react';
import {
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  Chip
} from '@mui/material';
import {
  People as PeopleIcon,
  Place as PlaceIcon,
  Diamond as GemIcon,
  Event as EventIcon,
  TrendingUp as TrendingUpIcon,
  Warning as WarningIcon
} from '@mui/icons-material';
import ChartWidget from '../components/ChartWidget';
import api from '../services/api';

const Dashboard = () => {
  const [stats, setStats] = useState({
    users: 0,
    pois: 0,
    gems: 0,
    events: 0
  });
  const [loading, setLoading] = useState(true);
  const [userGrowthData, setUserGrowthData] = useState([]);
  const [poiCategoryData, setPoiCategoryData] = useState([]);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      // In a real implementation, you would call your API endpoints
      // For now, we'll use mock data
      setTimeout(() => {
        setStats({
          users: 1247,
          pois: 156,
          gems: 89,
          events: 23
        });
        
        setUserGrowthData([
          { name: 'Jan', value: 65 },
          { name: 'Feb', value: 59 },
          { name: 'Mar', value: 80 },
          { name: 'Apr', value: 81 },
          { name: 'May', value: 56 },
          { name: 'Jun', value: 55 }
        ]);
        
        setPoiCategoryData([
          { name: 'Historical', value: 45, color: '#d4af37' },
          { name: 'Cultural', value: 32, color: '#8b0000' },
          { name: 'Natural', value: 28, color: '#c19e5f' },
          { name: 'Religious', value: 31, color: '#ff7f50' }
        ]);
        
        setLoading(false);
      }, 1000);
    } catch (error) {
      console.error('Error fetching dashboard ', error);
      setLoading(false);
    }
  };

  const StatCard = ({ title, value, icon, color = '#d4af37' }) => (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Box>
            <Typography color="textSecondary" gutterBottom>
              {title}
            </Typography>
            <Typography variant="h4">
              {value}
            </Typography>
          </Box>
          <Box sx={{ 
            backgroundColor: color, 
            borderRadius: '50%', 
            padding: 1,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            {icon}
          </Box>
        </Box>
      </CardContent>
    </Card>
  );

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Typography variant="h4" sx={{ mb: 3 }}>
        Dashboard
      </Typography>
      
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard 
            title="Total Users" 
            value={stats.users} 
            icon={<PeopleIcon sx={{ color: 'white' }} />} 
            color="#d4af37"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard 
            title="POIs" 
            value={stats.pois} 
            icon={<PlaceIcon sx={{ color: 'white' }} />} 
            color="#8b0000"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard 
            title="Gems" 
            value={stats.gems} 
            icon={<GemIcon sx={{ color: 'white' }} />} 
            color="#c19e5f"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard 
            title="Events" 
            value={stats.events} 
            icon={<EventIcon sx={{ color: 'white' }} />} 
            color="#ff7f50"
          />
        </Grid>
      </Grid>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={8}>
          <ChartWidget 
            title="User Growth" 
            data={userGrowthData} 
            type="bar"
          />
        </Grid>
        <Grid item xs={12} md={4}>
          <ChartWidget 
            title="POI Categories" 
            data={poiCategoryData} 
            type="pie"
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" sx={{ mb: 2 }}>
              Recent Activity
            </Typography>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <Chip label="New User" color="primary" size="small" sx={{ mr: 1 }} />
              <Typography variant="body2">
                John Doe registered 2 hours ago
              </Typography>
            </Box>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <Chip label="New POI" color="secondary" size="small" sx={{ mr: 1 }} />
              <Typography variant="body2">
                Amber Fort submitted for review
              </Typography>
            </Box>
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <Chip label="Gem Approved" color="success" size="small" sx={{ mr: 1 }} />
              <Typography variant="body2">
                Local cuisine gem approved
              </Typography>
            </Box>
          </Paper>
        </Grid>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" sx={{ mb: 2 }}>
              System Status
            </Typography>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <TrendingUpIcon sx={{ color: 'green', mr: 1 }} />
              <Typography variant="body2">
                API Response Time: 45ms
              </Typography>
            </Box>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <TrendingUpIcon sx={{ color: 'green', mr: 1 }} />
              <Typography variant="body2">
                Database Connection: Healthy
              </Typography>
            </Box>
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <WarningIcon sx={{ color: 'orange', mr: 1 }} />
              <Typography variant="body2">
                2 pending user reports
              </Typography>
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};