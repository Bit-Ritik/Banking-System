import React, { useState } from 'react';
import axios from 'axios';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Button,
  Typography,
  CircularProgress,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions
} from '@mui/material';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

function ReportsPage() {
  const [reports, setReports] = useState({});
  const [loading, setLoading] = useState(false);
  const [selectedReport, setSelectedReport] = useState(null);
  const [dateRange, setDateRange] = useState({ start: '', end: '' });

  const generateReport = async (reportType) => {
    try {
      setLoading(true);
      const token = localStorage.getItem('access_token');
      const headers = { Authorization: `Bearer ${token}` };

      let response;
      switch (reportType) {
        case 'transaction-summary':
          response = await axios.get(
            `${API_BASE_URL}/api/reports/transaction-summary`,
            { headers }
          );
          break;
        case 'spending-analysis':
          response = await axios.get(
            `${API_BASE_URL}/api/reports/spending-analysis`,
            { headers }
          );
          break;
        case 'risk-assessment':
          response = await axios.get(
            `${API_BASE_URL}/api/reports/risk-assessment`,
            { headers }
          );
          break;
        default:
          return;
      }

      setReports({
        ...reports,
        [reportType]: response.data.report
      });
      setSelectedReport(response.data.report);
    } catch (error) {
      console.error('Failed to generate report:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box py={4}>
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        Financial Reports
      </Typography>

      <Grid container spacing={3}>
        {/* Transaction Summary Report */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Transaction Summary
              </Typography>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                Overview of all your transactions during a selected period
              </Typography>
              <Button
                variant="contained"
                color="primary"
                fullWidth
                onClick={() => generateReport('transaction-summary')}
                disabled={loading}
              >
                Generate Report
              </Button>
            </CardContent>
          </Card>
        </Grid>

        {/* Spending Analysis Report */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Spending Analysis
              </Typography>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                Detailed breakdown of your spending by category
              </Typography>
              <Button
                variant="contained"
                color="primary"
                fullWidth
                onClick={() => generateReport('spending-analysis')}
                disabled={loading}
              >
                Generate Report
              </Button>
            </CardContent>
          </Card>
        </Grid>

        {/* Risk Assessment Report */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Risk Assessment
              </Typography>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                Security and fraud risk analysis of your account
              </Typography>
              <Button
                variant="contained"
                color="primary"
                fullWidth
                onClick={() => generateReport('risk-assessment')}
                disabled={loading}
              >
                Generate Report
              </Button>
            </CardContent>
          </Card>
        </Grid>

        {/* Compliance Report */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Compliance Report
              </Typography>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                KYC, AML, and regulatory compliance status
              </Typography>
              <Button
                variant="contained"
                color="primary"
                fullWidth
                disabled
              >
                Generate Report
              </Button>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Report Details Modal */}
      <Dialog
        open={!!selectedReport}
        onClose={() => setSelectedReport(null)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>Report Details</DialogTitle>
        <DialogContent>
          {selectedReport && (
            <Box>
              <Typography variant="h6">{selectedReport.report_type}</Typography>
              <Typography variant="body2" color="textSecondary">
                Generated: {new Date(selectedReport.generated_at).toLocaleString()}
              </Typography>
              <Box sx={{ mt: 2 }}>
                <pre>{JSON.stringify(selectedReport, null, 2)}</pre>
              </Box>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSelectedReport(null)}>Close</Button>
          <Button
            variant="contained"
            onClick={() => {
              // Export logic
              const dataStr = JSON.stringify(selectedReport, null, 2);
              const dataBlob = new Blob([dataStr], { type: 'application/json' });
              const url = URL.createObjectURL(dataBlob);
              const link = document.createElement('a');
              link.href = url;
              link.download = `report-${selectedReport.report_id}.json`;
              link.click();
            }}
          >
            Export
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}

export default ReportsPage;
