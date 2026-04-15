import axios from 'axios';

export const expressAPI = axios.create({
  baseURL: 'http://localhost:5000/api',
});

export const mlAPI = axios.create({
  baseURL: 'http://localhost:8000',
});

// Attach JWT token to every Express request automatically
expressAPI.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});