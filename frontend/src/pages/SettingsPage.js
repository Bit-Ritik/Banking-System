import React, { useState } from 'react';
import axios from 'axios';
import {
  Box,
  Card,
  CardContent,
  Button,
  Typography,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Switch,
  FormControlLabel,
  Alert,
  Grid,
  Divider
} from '@mui/material';
import { Formik, Form, Field } from 'formik';
import * as Yup from 'yup';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const passwordValidationSchema = Yup.object().shape({
  current_password: Yup.string().required('Current password is required'),
  new_password: Yup.string()
    .min(8, 'Password must be at least 8 characters')
    .required('New password is required'),
  confirm_password: Yup.string()
    .oneOf([Yup.ref('new_password'), null], 'Passwords must match')
    .required('Confirm password is required')
});

function SettingsPage() {
  const [user, setUser] = useState(JSON.parse(localStorage.getItem('user') || '{}'));
  const [twoFactorEnabled, setTwoFactorEnabled] = useState(false);
  const [openPasswordDialog, setOpenPasswordDialog] = useState(false);
  const [openTwoFADialog, setOpenTwoFADialog] = useState(false);
  const [openEditProfileDialog, setOpenEditProfileDialog] = useState(false);
  const [editFormData, setEditFormData] = useState({
    full_name: user.full_name || '',
    phone: user.phone || '',
    address: user.address || ''
  });
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);

  const handleChangePassword = async (values) => {
    try {
      setError(null);
      const token = localStorage.getItem('access_token');
      const response = await axios.post(
        `${API_BASE_URL}/api/auth/change-password`,
        {
          current_password: values.current_password,
          new_password: values.new_password
        },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      
      setSuccess('Password changed successfully');
      setOpenPasswordDialog(false);
      setTimeout(() => setSuccess(null), 3000);
    } catch (error) {
      setError(error.response?.data?.error || 'Failed to change password');
      console.error('Failed to change password:', error);
    }
  };

  const handleEditProfile = async (values) => {
    try {
      setError(null);
      const token = localStorage.getItem('access_token');
      const response = await axios.put(
        `${API_BASE_URL}/api/auth/profile`,
        values,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      
      const updatedUser = response.data.user;
      setUser(updatedUser);
      localStorage.setItem('user', JSON.stringify(updatedUser));
      
      setSuccess('Profile updated successfully');
      setOpenEditProfileDialog(false);
      setTimeout(() => setSuccess(null), 3000);
    } catch (error) {
      setError(error.response?.data?.error || 'Failed to update profile');
      console.error('Failed to update profile:', error);
    }
  };

  const handleEnableTwoFA = async (method) => {
    try {
      setError(null);
      const token = localStorage.getItem('access_token');
      await axios.post(
        `${API_BASE_URL}/api/auth/enable-2fa`,
        { method },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setTwoFactorEnabled(true);
      setOpenTwoFADialog(false);
      setSuccess('Two-factor authentication enabled');
      setTimeout(() => setSuccess(null), 3000);
    } catch (error) {
      setError(error.response?.data?.error || 'Failed to enable 2FA');
      console.error('Failed to enable 2FA:', error);
    }
  };

  return (
    <Box py={4}>
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        Settings
      </Typography>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
      {success && <Alert severity="success" sx={{ mb: 2 }}>{success}</Alert>}

      <Grid container spacing={3}>
        {/* Account Settings */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Account Information
              </Typography>
              <Divider sx={{ my: 2 }} />
              <Box mb={2}>
                <Typography variant="body2" color="textSecondary">
                  Email
                </Typography>
                <Typography variant="body1">
                  {user.email}
                </Typography>
              </Box>
              <Box mb={2}>
                <Typography variant="body2" color="textSecondary">
                  Username
                </Typography>
                <Typography variant="body1">
                  {user.username}
                </Typography>
              </Box>
              <Button
                variant="outlined"
                color="primary"
                fullWidth
                onClick={() => setOpenEditProfileDialog(true)}
              >
                Edit Profile
              </Button>
            </CardContent>
          </Card>
        </Grid>

        {/* Security Settings */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Security Settings
              </Typography>
              <Divider sx={{ my: 2 }} />
              <Box mb={2}>
                <Button
                  variant="outlined"
                  color="primary"
                  fullWidth
                  onClick={() => setOpenPasswordDialog(true)}
                >
                  Change Password
                </Button>
              </Box>
              <Box>
                <FormControlLabel
                  control={
                    <Switch
                      checked={twoFactorEnabled}
                      onChange={(e) => {
                        if (e.target.checked) {
                          setOpenTwoFADialog(true);
                        }
                      }}
                    />
                  }
                  label="Enable Two-Factor Authentication"
                />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Notification Settings */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Notification Preferences
              </Typography>
              <Divider sx={{ my: 2 }} />
              <Box mb={1}>
                <FormControlLabel
                  control={<Switch defaultChecked />}
                  label="Email notifications for transactions"
                />
              </Box>
              <Box mb={1}>
                <FormControlLabel
                  control={<Switch defaultChecked />}
                  label="Fraud alerts"
                />
              </Box>
              <Box>
                <FormControlLabel
                  control={<Switch />}
                  label="Marketing emails"
                />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Privacy Settings */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Privacy & Data
              </Typography>
              <Divider sx={{ my: 2 }} />
              <Alert severity="info" sx={{ mb: 2 }}>
                Your data is encrypted and protected according to GDPR regulations
              </Alert>
              <Button
                variant="outlined"
                color="primary"
                fullWidth
                sx={{ mb: 1 }}
              >
                Download My Data
              </Button>
              <Button
                variant="outlined"
                color="error"
                fullWidth
              >
                Delete Account
              </Button>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Change Password Dialog */}
      <Dialog open={openPasswordDialog} onClose={() => setOpenPasswordDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Change Password</DialogTitle>
        <DialogContent>
          <Formik
            initialValues={{
              current_password: '',
              new_password: '',
              confirm_password: ''
            }}
            validationSchema={passwordValidationSchema}
            onSubmit={handleChangePassword}
          >
            {({ errors, touched, isSubmitting }) => (
              <Form>
                <Field
                  as={TextField}
                  fullWidth
                  label="Current Password"
                  name="current_password"
                  type="password"
                  margin="normal"
                  error={touched.current_password && !!errors.current_password}
                  helperText={touched.current_password && errors.current_password}
                />
                <Field
                  as={TextField}
                  fullWidth
                  label="New Password"
                  name="new_password"
                  type="password"
                  margin="normal"
                  error={touched.new_password && !!errors.new_password}
                  helperText={touched.new_password && errors.new_password}
                />
                <Field
                  as={TextField}
                  fullWidth
                  label="Confirm Password"
                  name="confirm_password"
                  type="password"
                  margin="normal"
                  error={touched.confirm_password && !!errors.confirm_password}
                  helperText={touched.confirm_password && errors.confirm_password}
                />
                <DialogActions sx={{ mt: 2, px: 0 }}>
                  <Button onClick={() => setOpenPasswordDialog(false)}>Cancel</Button>
                  <Button type="submit" color="primary" variant="contained" disabled={isSubmitting}>
                    Update Password
                  </Button>
                </DialogActions>
              </Form>
            )}
          </Formik>
        </DialogContent>
      </Dialog>

      {/* Edit Profile Dialog */}
      <Dialog open={openEditProfileDialog} onClose={() => setOpenEditProfileDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Edit Profile</DialogTitle>
        <DialogContent>
          <Formik
            initialValues={editFormData}
            onSubmit={handleEditProfile}
          >
            {({ values, isSubmitting }) => (
              <Form>
                <TextField
                  fullWidth
                  label="Full Name"
                  name="full_name"
                  value={values.full_name}
                  onChange={(e) => setEditFormData({ ...editFormData, full_name: e.target.value })}
                  margin="normal"
                />
                <TextField
                  fullWidth
                  label="Phone"
                  name="phone"
                  value={values.phone}
                  onChange={(e) => setEditFormData({ ...editFormData, phone: e.target.value })}
                  margin="normal"
                />
                <TextField
                  fullWidth
                  label="Address"
                  name="address"
                  value={values.address}
                  onChange={(e) => setEditFormData({ ...editFormData, address: e.target.value })}
                  margin="normal"
                  multiline
                  rows={2}
                />
                <DialogActions sx={{ mt: 2, px: 0 }}>
                  <Button onClick={() => setOpenEditProfileDialog(false)}>Cancel</Button>
                  <Button 
                    type="button" 
                    color="primary" 
                    variant="contained" 
                    disabled={isSubmitting}
                    onClick={() => handleEditProfile(values)}
                  >
                    Save Changes
                  </Button>
                </DialogActions>
              </Form>
            )}
          </Formik>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenTwoFADialog(false)}>Cancel</Button>
          <Button
            color="primary"
            variant="contained"
            onClick={() => handleEnableTwoFA('email')}
          >
            Email
          </Button>
          <Button
            color="primary"
            variant="contained"
            onClick={() => handleEnableTwoFA('sms')}
          >
            SMS
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}

export default SettingsPage;
