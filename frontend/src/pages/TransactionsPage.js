import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  Box,
  Card,
  CardContent,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  CircularProgress,
  Typography,
  Chip,
  Grid
} from '@mui/material';
import { Formik, Form, Field } from 'formik';
import * as Yup from 'yup';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const transactionValidationSchema = Yup.object().shape({
  amount: Yup.number().positive('Amount must be positive').required('Amount is required'),
  transaction_type: Yup.string().required('Transaction type is required'),
  description: Yup.string()
});

function TransactionsPage() {
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [openDialog, setOpenDialog] = useState(false);
  const [filteredTransactions, setFilteredTransactions] = useState([]);

  useEffect(() => {
    fetchTransactions();
  }, []);

  const fetchTransactions = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('access_token');
      const response = await axios.get(
        `${API_BASE_URL}/api/transactions/list`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setTransactions(response.data.transactions);
      setFilteredTransactions(response.data.transactions);
    } catch (error) {
      console.error('Failed to fetch transactions:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTransaction = async (values) => {
    try {
      const token = localStorage.getItem('access_token');
      await axios.post(
        `${API_BASE_URL}/api/transactions/create`,
        values,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setOpenDialog(false);
      fetchTransactions();
    } catch (error) {
      console.error('Failed to create transaction:', error);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed':
        return 'success';
      case 'pending':
        return 'warning';
      case 'failed':
        return 'error';
      case 'fraud_detected':
        return 'error';
      default:
        return 'default';
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box py={4}>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">Transactions</Typography>
        <Button variant="contained" color="primary" onClick={() => setOpenDialog(true)}>
          New Transaction
        </Button>
      </Box>

      <TableContainer component={Card}>
        <Table>
          <TableHead>
            <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
              <TableCell>ID</TableCell>
              <TableCell>Type</TableCell>
              <TableCell>Amount</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Fraud Score</TableCell>
              <TableCell>Date</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {filteredTransactions.map((transaction) => (
              <TableRow key={transaction.transaction_id} hover>
                <TableCell sx={{ fontSize: '0.9rem' }}>
                  {transaction.transaction_id.substring(0, 8)}...
                </TableCell>
                <TableCell>{transaction.transaction_type}</TableCell>
                <TableCell>${transaction.amount.toFixed(2)}</TableCell>
                <TableCell>
                  <Chip
                    label={transaction.status}
                    color={getStatusColor(transaction.status)}
                    size="small"
                  />
                </TableCell>
                <TableCell>
                  <Chip
                    label={transaction.fraud_score.toFixed(2)}
                    variant="outlined"
                    size="small"
                    color={transaction.fraud_score > 0.85 ? 'error' : 'default'}
                  />
                </TableCell>
                <TableCell>
                  {new Date(transaction.created_at).toLocaleDateString()}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {/* Create Transaction Dialog */}
      <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Create New Transaction</DialogTitle>
        <DialogContent>
          <Formik
            initialValues={{
              amount: '',
              transaction_type: 'transfer',
              description: '',
              recipient_id: ''
            }}
            validationSchema={transactionValidationSchema}
            onSubmit={handleCreateTransaction}
          >
            {({ errors, touched }) => (
              <Form>
                <Field
                  as={TextField}
                  fullWidth
                  label="Amount"
                  name="amount"
                  type="number"
                  margin="normal"
                  error={touched.amount && !!errors.amount}
                  helperText={touched.amount && errors.amount}
                />
                <Field
                  as={TextField}
                  fullWidth
                  select
                  label="Transaction Type"
                  name="transaction_type"
                  margin="normal"
                  SelectProps={{
                    native: true
                  }}
                >
                  <option value="transfer">Transfer</option>
                  <option value="deposit">Deposit</option>
                  <option value="withdrawal">Withdrawal</option>
                  <option value="payment">Payment</option>
                </Field>
                <Field
                  as={TextField}
                  fullWidth
                  label="Description"
                  name="description"
                  margin="normal"
                />
              </Form>
            )}
          </Formik>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDialog(false)}>Cancel</Button>
          <Button onClick={() => {
            // Handle form submission
            setOpenDialog(false);
          }} color="primary" variant="contained">
            Create
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}

export default TransactionsPage;
