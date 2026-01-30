import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Formik, Form, Field } from 'formik';
import * as Yup from 'yup';
import axios from 'axios';
import {
  Container,
  Box,
  Card,
  Button,
  TextField,
  Typography,
  Link,
  CircularProgress,
  Alert,
  IconButton
} from '@mui/material';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const validationSchema = Yup.object().shape({
  email: Yup.string().email('Invalid email').required('Email is required'),
  username: Yup.string().required('Username is required'),
  full_name: Yup.string().required('Full name is required'),
  password: Yup.string()
    .min(8, 'Password must be at least 8 characters')
    .matches(
      /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])/,
      'Password must contain uppercase, lowercase, number, and special character'
    )
    .required('Password is required'),
  confirm_password: Yup.string()
    .oneOf([Yup.ref('password'), null], 'Passwords must match')
    .required('Confirm password is required')
});

function RegisterPage({ showSnackbar }) {
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);
  const [passwordStrength, setPasswordStrength] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const handlePasswordChange = (password) => {
    if (password) {
      // Simple client-side validation
      const isStrong = 
        password.length >= 8 &&
        /[a-z]/.test(password) &&
        /[A-Z]/.test(password) &&
        /\d/.test(password) &&
        /[@$!%*?&]/.test(password);
      
      setPasswordStrength(isStrong ? 'Strong' : 'Weak');
    } else {
      setPasswordStrength('');
    }
  };

  const handleSubmit = async (values) => {
    setIsLoading(true);
    try {
      const response = await axios.post(`${API_BASE_URL}/api/auth/register`, {
        email: values.email,
        username: values.username,
        password: values.password,
        full_name: values.full_name
      });

      if (response.data.success) {
        showSnackbar('Registration successful! Please login.', 'success');
        navigate('/login');
      }
    } catch (error) {
      showSnackbar(error.response?.data?.error || 'Registration failed', 'error');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Box
      display="flex"
      justifyContent="center"
      alignItems="center"
      minHeight="100vh"
      sx={{ backgroundColor: '#f5f5f5', py: 4 }}
    >
      <Container maxWidth="sm">
        <Card sx={{ p: 4 }}>
          <Typography variant="h4" gutterBottom align="center" sx={{ mb: 3, color: '#1976d2' }}>
            Create Account
          </Typography>

          <Alert severity="info" sx={{ mb: 2 }}>
            Your password must contain uppercase, lowercase, numbers, and special characters
          </Alert>
          
          <Formik
            initialValues={{
              email: '',
              username: '',
              full_name: '',
              password: '',
              confirm_password: ''
            }}
            validationSchema={validationSchema}
            onSubmit={handleSubmit}
          >
            {({ touched, errors, values }) => (
              <Form>
                <Field
                  as={TextField}
                  fullWidth
                  label="Email"
                  name="email"
                  type="email"
                  margin="normal"
                  error={touched.email && !!errors.email}
                  helperText={touched.email && errors.email}
                />

                <Field
                  as={TextField}
                  fullWidth
                  label="Username"
                  name="username"
                  margin="normal"
                  error={touched.username && !!errors.username}
                  helperText={touched.username && errors.username}
                />

                <Field
                  as={TextField}
                  fullWidth
                  label="Full Name"
                  name="full_name"
                  margin="normal"
                  error={touched.full_name && !!errors.full_name}
                  helperText={touched.full_name && errors.full_name}
                />
                
                <Field
                  as={TextField}
                  fullWidth
                  label="Password"
                  name="password"
                  type={showPassword ? "text" : "password"}
                  margin="normal"
                  error={touched.password && !!errors.password}
                  helperText={touched.password && errors.password}
                  InputProps={{
                    endAdornment: (
                      <IconButton
                        onClick={() => setShowPassword(!showPassword)}
                        edge="end"
                        tabIndex={-1}
                        onMouseDown={(e) => e.preventDefault()}
                      >
                        {showPassword ? '🔓' : '🔒'}
                      </IconButton>
                    )
                  }}
                  onBlur={() => {
                    if (values.password) {
                      handlePasswordChange(values.password);
                    }
                  }}
                />

                {passwordStrength && (
                  <Typography variant="caption" display="block" sx={{ mt: 1, color: passwordStrength === 'Strong' ? 'green' : 'orange' }}>
                    Password strength: {passwordStrength}
                  </Typography>
                )}

                <Field
                  as={TextField}
                  fullWidth
                  label="Confirm Password"
                  name="confirm_password"
                  type={showConfirmPassword ? "text" : "password"}
                  margin="normal"
                  error={touched.confirm_password && !!errors.confirm_password}
                  helperText={touched.confirm_password && errors.confirm_password}
                  InputProps={{
                    endAdornment: (
                      <IconButton
                        onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                        edge="end"
                        tabIndex={-1}
                        onMouseDown={(e) => e.preventDefault()}
                      >
                        {showConfirmPassword ? '🔓' : '🔒'}
                      </IconButton>
                    )
                  }}
                />
                
                <Button
                  fullWidth
                  variant="contained"
                  color="primary"
                  type="submit"
                  sx={{ mt: 3 }}
                  disabled={isLoading}
                >
                  {isLoading ? <CircularProgress size={24} /> : 'Register'}
                </Button>
              </Form>
            )}
          </Formik>

          <Box mt={2} textAlign="center">
            <Typography variant="body2">
              Already have an account?{' '}
              <Link href="/login" underline="hover" sx={{ cursor: 'pointer' }}>
                Login here
              </Link>
            </Typography>
          </Box>
        </Card>
      </Container>
    </Box>
  );
}

export default RegisterPage;
