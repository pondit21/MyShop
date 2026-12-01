import axios from 'axios'

const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')

export const api = axios.create({ baseURL: API_BASE_URL, headers: { 'Content-Type': 'application/json' } })

api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export interface Product {
  id: string; name: string; slug: string; sku?: string | null; description: string | null; short_description: string | null
  price: number; sale_price: number | null; stock_quantity: number; category_id: string | null
  vendor_id: string; image_url: string | null; status: string; is_featured: boolean; is_active: boolean; tags: string | null
}
export interface Category { id: string; name: string; slug: string; description: string | null; image_url: string | null; is_active: boolean }
export interface Page<T> { total: number; products?: T[]; categories?: T[] }
export interface LoginRequest { email: string; password: string }
export interface RegisterRequest extends LoginRequest { full_name: string; phone?: string }
export interface Vendor {
  id: string; store_name: string; store_slug: string; description: string | null; status: 'pending' | 'approved' | 'rejected' | 'suspended'
}
export interface VendorApplication extends Vendor { business_email?: string | null; business_phone?: string | null; business_address?: string | null }

export const categoryApi = {
  getAll: (params?: { skip?: number; limit?: number; is_active?: boolean }) => api.get<Page<Category> & { categories: Category[] }>('/api/v1/categories/', { params }),
  getById: (id: string) => api.get<Category>(`/api/v1/categories/${id}`),
  create: (data: Partial<Category>) => api.post<Category>('/api/v1/categories/', data),
  update: (id: string, data: Partial<Category>) => api.put<Category>(`/api/v1/categories/${id}`, data),
  delete: (id: string) => api.delete(`/api/v1/categories/${id}`),
}

export const productApi = {
  getAll: (params?: { skip?: number; limit?: number; category_id?: string; status?: string; is_active?: boolean }) => api.get<Page<Product> & { products: Product[] }>('/api/v1/products/', { params }),
  getMine: () => api.get<Page<Product> & { products: Product[] }>('/api/v1/products/vendor/me'),
  getById: (id: string) => api.get<Product>(`/api/v1/products/${id}`),
  create: (data: Partial<Product>) => api.post<Product>('/api/v1/products/', data),
  update: (id: string, data: Partial<Product>) => api.put<Product>(`/api/v1/products/${id}`, data),
  delete: (id: string) => api.delete(`/api/v1/products/${id}`),
}

export const vendorApi = {
  getAll: () => api.get<{ vendors: Vendor[]; total: number }>('/api/v1/vendors/', { params: { limit: 100 } }),
  apply: (data: { store_name: string; description?: string; business_email?: string; business_phone?: string; business_address?: string }) => api.post<Vendor>('/api/v1/vendors/apply', data),
  getMine: () => api.get<Vendor>('/api/v1/vendors/me'),
  listApplications: (status = 'pending') => api.get<{ vendors: VendorApplication[]; total: number }>('/api/v1/vendors/admin/all', { params: { status } }),
  review: (vendorId: string, status: 'approved' | 'rejected') => api.patch<VendorApplication>(`/api/v1/vendors/admin/${vendorId}/review`, { status }),
}

export const authApi = {
  register: (data: RegisterRequest) => api.post('/api/v1/auth/register', data),
  login: (data: LoginRequest) => api.post<{ access_token: string; refresh_token: string; token_type: string; expires_in: number }>('/api/v1/auth/login/json', data),
  me: () => api.get('/api/v1/auth/me'),
  refresh: (data: { refresh_token: string }) => api.post('/api/v1/auth/refresh', data),
}
