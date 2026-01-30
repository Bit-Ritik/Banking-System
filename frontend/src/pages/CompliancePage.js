import React, { useState } from 'react';
import axios from 'axios';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Button,
  Typography,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  Alert,
  Chip
} from '@mui/material';
import { Formik, Form, Field } from 'formik';
import * as Yup from 'yup';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const kycValidationSchema = Yup.object().shape({
  kyc_document_id: Yup.string().required('Document ID is required'),
  document_type: Yup.string().required('Document type is required')
});

function CompliancePage() {
  const [complianceStatus, setComplianceStatus] = useState({
    kyc_verified: false,
    aml_risk_level: 'low'
  });
  const [openKYCDialog, setOpenKYCDialog] = useState(false);
  const [kycResult, setKycResult] = useState(null);

  const handleKYCSubmit = async (values) => {
    try {
      const token = localStorage.getItem('access_token');
      const response = await axios.post(
        `${API_BASE_URL}/api/compliance/kyc-verify`,
        values,
        { headers: { Authorization: `Bearer ${token}` } }
      );

      if (response.data.success) {
        setKycResult({
          success: true,
          message: 'KYC verification completed successfully'
        });
        setComplianceStatus({
          ...complianceStatus,
          kyc_verified: true
        });
      }
    } catch (error) {
      setKycResult({
        success: false,
        message: error.response?.data?.error || 'KYC verification failed'
      });
    }
  };

  return (
    <Box py={4}>
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        Compliance & Regulations
      </Typography>

      <Grid container spacing={3}>
        {/* KYC Status */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Know Your Customer (KYC)
              </Typography>
              <Box mb={2}>
                <Chip
                  label={complianceStatus.kyc_verified ? 'Verified' : 'Pending'}
                  color={complianceStatus.kyc_verified ? 'success' : 'warning'}
                />
              </Box>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                KYC verification is required to access all banking features and comply with regulations.
              </Typography>
              <Button
                variant="contained"
                color="primary"
                fullWidth
                onClick={() => setOpenKYCDialog(true)}
                disabled={complianceStatus.kyc_verified}
              >
                {complianceStatus.kyc_verified ? 'Verified' : 'Verify Now'}
              </Button>
            </CardContent>
          </Card>
        </Grid>

        {/* AML Status */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Anti-Money Laundering (AML)
              </Typography>
              <Box mb={2}>
                <Chip
                  label={`Risk Level: ${complianceStatus.aml_risk_level.toUpperCase()}`}
                  color={
                    complianceStatus.aml_risk_level === 'high'
                      ? 'error'
                      : complianceStatus.aml_risk_level === 'medium'
                      ? 'warning'
                      : 'success'
                  }
                />
              </Box>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                Your account is monitored for suspicious activities and compliance with AML regulations.
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Document Verification */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Document Verification
              </Typography>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                Upload and verify your identity documents for enhanced security
              </Typography>
              <Button
                variant="outlined"
                color="primary"
                fullWidth
              >
                Upload Documents
              </Button>
            </CardContent>
          </Card>
        </Grid>

        {/* Sanctions Check */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Sanctions List Check
              </Typography>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                Your account is regularly checked against international sanctions lists
              </Typography>
              <Chip label="Not Sanctioned" color="success" fullWidth />
            </CardContent>
          </Card>
        </Grid>

        {/* Regulatory Information */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Regulatory Information
              </Typography>
              <Alert severity="info" sx={{ mb: 2 }}>
                This banking system complies with GDPR, PCI-DSS, and local financial regulations
              </Alert>
              <Grid container spacing={2}>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body2">
                    <strong>Data Protection:</strong> Your data is encrypted and protected
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body2">
                    <strong>Privacy Policy:</strong> We respect your privacy and comply with GDPR
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body2">
                    <strong>Transaction Reporting:</strong> Large transactions are reported as required
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body2">
                    <strong>Two-Factor Authentication:</strong> Enhanced security for your account
                  </Typography>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* KYC Verification Dialog */}
      <Dialog open={openKYCDialog} onClose={() => setOpenKYCDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>KYC Verification</DialogTitle>
        <DialogContent>
          {kycResult && (
            <Alert severity={kycResult.success ? 'success' : 'error'} sx={{ mb: 2 }}>
              {kycResult.message}
            </Alert>
          )}
          <Formik
            initialValues={{
              kyc_document_id: '',
              document_type: 'ID'
            }}
            validationSchema={kycValidationSchema}
            onSubmit={handleKYCSubmit}
          >
            {({ errors, touched, isSubmitting }) => (
              <Form>
                <Field
                  as={TextField}
                  fullWidth
                  label="Document ID"
                  name="kyc_document_id"
                  margin="normal"
                  error={touched.kyc_document_id && !!errors.kyc_document_id}
                  helperText={touched.kyc_document_id && errors.kyc_document_id}
                />
                <Field
                  as={TextField}
                  fullWidth
                  select
                  label="Document Type"
                  name="document_type"
                  margin="normal"
                  SelectProps={{ native: true }}
                >
                  <option value="ID">National ID</option>
                  <option value="PASSPORT">Passport</option>
                  <option value="DRIVING_LICENSE">Driving License</option>
                </Field>
                <Box sx={{ mt: 3, display: 'flex', gap: 1, justifyContent: 'flex-end' }}>
                  <Button onClick={() => setOpenKYCDialog(false)}>Cancel</Button>
                  <Button type="submit" color="primary" variant="contained" disabled={isSubmitting}>
                    Verify
                  </Button>
                </Box>
              </Form>
            )}
          </Formik>
        </DialogContent>
      </Dialog>
    </Box>
  );
}

export default CompliancePage;
