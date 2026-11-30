import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Categories API
export const categoryApi = {
  getAll: () => api.get('/api/v1/categories/'),
  getById: (id: string) => api.get(`/api/v1/categories/${id}/`),
  create: (data: any) => api.post('/api/v1/categories/', data),
  update: (id: string, data: any) => api.put(`/api/v1/categories/${id}/`, data),
  delete: (id: string) => api.delete(`/api/v1/categories/${id}/`),
};

// Products API
export const productApi = {
  getAll: (params?: { skip?: number; limit?: number; category_id?: string; status?: string }) =>
    api.get('/api/v1/products/', { params }),
  getById: (id: string) => api.get(`/api/v1/products/${id}/`),
  create: (data: any) => api.post('/api/v1/products/', data),
  update: (id: string, data: any) => api.put(`/api/v1/products/${id}/`, data),
  delete: (id: string) => api.delete(`/api/v1/products/${id}/`),
};

// Auth API
export const authApi = {
  register: (data: any) => api.post('/api/v1/auth/register', data),
  login: (data: any) => api.post('/api/v1/auth/login/json', data),
  me: () => api.get('/api/v1/auth/me'),
  refresh: (data: any) => api.post('/api/v1/auth/refresh', data),
};