import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  Chip
} from '@mui/material';
import {
  TrendingUp as TrendingUpIcon,
  People as PeopleIcon,
  Place as PlaceIcon,
  Diamond as GemIcon,
  Event as EventIcon
} from '@mui/icons-material';
import ChartWidget from '../components/ChartWidget';

const Analytics = () => {
  const [stats, setStats] = useState({
    totalUsers: 1247,
    activeUsers: 892,
    totalPOIs: 156,
    totalGems: 89,
    totalEvents: 23
  });

  const [userGrowthData, setUserGrowthData] = useState([
    { name: 'Jan', value: 65 },
    { name: 'Feb', value: 59 },
    { name: 'Mar', value: 80 },
    { name: 'Apr', value: 81 },
    { name: 'May', value: 56 },
    { name: 'Jun', value: 55 }
  ]);

  const [poiCategoryData, setPoiCategoryData] = useState([
    { name: 'Historical', value: 45 },
    { name: 'Cultural', value: 32 },
    { name: 'Natural', value: 28 },
    { name: 'Religious', value: 31 }
  ]);

  const [userActivityData, setUserActivityData] = useState([
    { name: 'Mon', value: 120 },
    { name: 'Tue', value: 190 },
    { name: 'Wed', value: 150 },
    { name: 'Thu', value: 210 },
    { name: 'Fri', value: 280 },
    { name: 'Sat', value: 320 },
    { name: 'Sun', value: 250 }
  ]);

  const StatCard = ({ title, value, icon, color = '#d4af37', change = null }) => (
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
            {change && (
              <Box sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
                <TrendingUpIcon sx={{ fontSize: 16, color: change > 0 ? 'green' : 'red', mr: 0.5 }} />
                <Typography variant="body2" sx={{ color: change > 0 ? 'green' : 'red' }}>
                  {change > 0 ? '+' : ''}{change}%
                </Typography>
              </Box>
            )}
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
        Analytics Dashboard
      </Typography>
      
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={2.4}>
          <StatCard 
            title="Total Users" 
            value={stats.totalUsers} 
            icon={<PeopleIcon sx={{ color: 'white' }} />} 
            color="#d4af37"
            change={12}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={2.4}>
          <StatCard 
            title="Active Users" 
            value={stats.activeUsers} 
            icon={<PeopleIcon sx={{ color: 'white' }} />} 
            color="#8b0000"
            change={8}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={2.4}>
          <StatCard 
            title="POIs" 
            value={stats.totalPOIs} 
            icon={<PlaceIcon sx={{ color: 'white' }} />} 
            color="#c19e5f"
            change={5}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={2.4}>
          <StatCard 
            title="Gems" 
            value={stats.totalGems} 
            icon={<GemIcon sx={{ color: 'white' }} />} 
            color="#ff7f50"
            change={15}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={2.4}>
          <StatCard 
            title="Events" 
            value={stats.totalEvents} 
            icon={<EventIcon sx={{ color: 'white' }} />} 
            color="#4b0082"
            change={3}
          />
        </Grid>
      </Grid>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={6}>
          <ChartWidget 
            title="User Growth (Last 6 Months)" 
            data={userGrowthData} 
            type="bar"
            height={300}
          />
        </Grid>
        <Grid item xs={12} md={6}>
          <ChartWidget 
            title="POI Categories Distribution" 
            data={poiCategoryData} 
            type="pie"
            height={300}
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12}>
          <ChartWidget 
            title="Daily User Activity" 
            data={userActivityData} 
            type="bar"
            height={300}
          />
        </Grid>
      </Grid>
    </Box>
  );
};