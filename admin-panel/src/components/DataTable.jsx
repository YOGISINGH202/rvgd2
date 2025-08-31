import React from 'react';
import {
  DataGrid,
  GridToolbar
} from '@mui/x-data-grid';
import {
  Box,
  Paper,
  Typography
} from '@mui/material';

const DataTable = ({ 
  rows, 
  columns, 
  loading = false, 
  title = '',
  onRowClick,
  pageSize = 10,
  ...props 
}) => {
  return (
    <Paper sx={{ p: 2, height: 600, width: '100%' }}>
      {title && (
        <Typography variant="h6" sx={{ mb: 2 }}>
          {title}
        </Typography>
      )}
      <Box sx={{ height: '100%', width: '100%' }}>
        <DataGrid
          rows={rows}
          columns={columns}
          loading={loading}
          pageSize={pageSize}
          rowsPerPageOptions={[5, 10, 25, 50]}
          checkboxSelection
          disableSelectionOnClick
          onRowClick={onRowClick}
          components={{
            Toolbar: GridToolbar,
          }}
          {...props}
        />
      </Box>
    </Paper>
  );
};

export default DataTable;