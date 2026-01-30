import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
});

export const setAuthToken = (token) => {
  if (token) {
    apiClient.defaults.headers.common['Authorization'] = `Bearer ${token}`;
  } else {
    delete apiClient.defaults.headers.common['Authorization'];
  }
};

// Authentication endpoints
export const loginUser = async (email, password) => {
  return apiClient.post('/api/auth/login', { email, password });
};

export const registerUser = async (userData) => {
  return apiClient.post('/api/auth/register', userData);
};

export const refreshToken = async () => {
  const refreshToken = localStorage.getItem('refresh_token');
  return apiClient.post('/api/auth/refresh', { refresh_token: refreshToken });
};

// Transaction endpoints
export const createTransaction = async (transactionData) => {
  return apiClient.post('/api/transactions/create', transactionData);
};

export const getTransactions = async (limit = 50) => {
  return apiClient.get(`/api/transactions/list?limit=${limit}`);
};

export const getTransaction = async (transactionId) => {
  return apiClient.get(`/api/transactions/${transactionId}`);
};

// Report endpoints
export const getTransactionSummary = async (startDate, endDate) => {
  return apiClient.get('/api/reports/transaction-summary', {
    params: { start_date: startDate, end_date: endDate }
  });
};

export const getSpendingAnalysis = async (startDate, endDate) => {
  return apiClient.get('/api/reports/spending-analysis', {
    params: { start_date: startDate, end_date: endDate }
  });
};

export const getRiskAssessment = async (periodDays = 30) => {
  return apiClient.get('/api/reports/risk-assessment', {
    params: { period_days: periodDays }
  });
};

// Analytics endpoints
export const getDashboardSummary = async () => {
  return apiClient.get('/api/analytics/dashboard-summary');
};

export const getAccountHealth = async () => {
  return apiClient.get('/api/analytics/account-health');
};

export const getTransactionInsights = async () => {
  return apiClient.get('/api/analytics/transaction-insights');
};

// Compliance endpoints
export const performKYCCheck = async (documentId, documentType) => {
  return apiClient.post('/api/compliance/kyc-verify', {
    kyc_document_id: documentId,
    document_type: documentType
  });
};

export const performAMLCheck = async (amount) => {
  return apiClient.post('/api/compliance/aml-check', { amount });
};

export default apiClient;
