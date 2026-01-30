import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  CircularProgress,
  LineChart,
  BarChart,
  PieChart
} from '@mui/material';
import {
  LineChart as RechartLine,
  BarChart as RechartBar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Line,
  Bar
} from 'recharts';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

function DashboardPage() {
  const [dashboardData, setDashboardData] = useState(null);
  const [accountHealth, setAccountHealth] = useState(null);
  const [insights, setInsights] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const token = localStorage.getItem('access_token');
      const headers = { Authorization: `Bearer ${token}` };

      const [dashboardRes, healthRes, insightsRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/api/analytics/dashboard-summary`, { headers }),
        axios.get(`${API_BASE_URL}/api/analytics/account-health`, { headers }),
        axios.get(`${API_BASE_URL}/api/analytics/transaction-insights`, { headers })
      ]);

      setDashboardData(dashboardRes.data.summary);
      setAccountHealth(healthRes.data);
      setInsights(insightsRes.data.insights);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Box p={3}>
        <Typography color="error">Error: {error}</Typography>
      </Box>
    );
  }

  return (
    <Box py={4}>
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        Dashboard
      </Typography>

      <Grid container spacing={3}>
        {/* Account Health Card */}
        {accountHealth && (
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Typography color="textSecondary" gutterBottom>
                  Account Health
                </Typography>
                <Typography variant="h5" sx={{ color: '#4caf50' }}>
                  {accountHealth.health_score}%
                </Typography>
                <Typography variant="caption">
                  {accountHealth.metrics.kyc_verified ? '✓ KYC Verified' : '✗ KYC Pending'}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        )}

        {/* Recent Transactions Card */}
        {dashboardData?.transactions && (
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Typography color="textSecondary" gutterBottom>
                  Recent Transactions
                </Typography>
                <Typography variant="h5">
                  {dashboardData.transactions.recent_count}
                </Typography>
                <Typography variant="caption">
                  Total: ${dashboardData.transactions.total_amount}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        )}

        {/* Average Transaction Card */}
        {dashboardData?.transactions && (
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Typography color="textSecondary" gutterBottom>
                  Avg Transaction
                </Typography>
                <Typography variant="h5">
                  ${dashboardData.transactions.average_amount}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        )}

        {/* Security Status Card */}
        {accountHealth && (
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Typography color="textSecondary" gutterBottom>
                  Security Status
                </Typography>
                <Typography variant="h6">
                  {accountHealth.metrics.two_factor_enabled ? '2FA: Enabled' : '2FA: Disabled'}
                </Typography>
                <Typography variant="caption">
                  Risk Level: {accountHealth.metrics.aml_risk_level}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        )}

        {/* Transaction Insights */}
        {insights && (
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Transaction Insights
                </Typography>
                <Box>
                  <Typography variant="body2">
                    Total Transactions: {insights.total_transactions}
                  </Typography>
                  <Typography variant="body2">
                    Completed: {insights.completed_transactions}
                  </Typography>
                  <Typography variant="body2">
                    Flagged: {insights.flagged_transactions}
                  </Typography>
                  <Typography variant="body2">
                    Fraud Percentage: {insights.fraud_percentage}%
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        )}

        {/* Account Information */}
        {dashboardData?.user && (
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Account Information
                </Typography>
                <Typography variant="body2">
                  Name: {dashboardData.user.full_name}
                </Typography>
                <Typography variant="body2">
                  Email: {dashboardData.user.email}
                </Typography>
                <Typography variant="body2">
                  Last Login: {new Date(dashboardData.user.last_login).toLocaleDateString()}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        )}
      </Grid>
    </Box>
  );
}

export default DashboardPage;
