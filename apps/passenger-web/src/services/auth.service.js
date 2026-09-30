import API from './api';

export const authService = {
  login: async (credentials) => {
    // Backend schema ke mutabiq { email, password } JSON object bhejna hai
    const response = await API.post('/auth/login', {
      email: credentials.email,
      password: credentials.password
    });
    
    if (response.data.access_token) {
      localStorage.setItem('token', response.data.access_token);
    }
    return response.data;
  },

  signup: async (userData) => {
    const response = await API.post('/auth/signup', userData);
    return response.data;
  },

  logout: () => {
    localStorage.removeItem('token');
  },

  getCurrentToken: () => {
    return localStorage.getItem('token');
  }
};