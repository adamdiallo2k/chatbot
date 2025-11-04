import axios, { AxiosInstance, AxiosError } from 'axios';
import type {
  RegisterRequest,
  LoginRequest,
  AuthResponse,
  ChatRequest,
  ChatResponse,
  ConversationHistoryResponse,
  ConversationsResponse,
  ApiError,
} from '../types';

// API Configuration
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

// Create axios instance
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add JWT token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiError>) => {
    if (error.response?.status === 401) {
      // Token expired or invalid - clear storage and redirect to login
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Authentication Services

export const authService = {
  /**
   * Register a new user
   */
  async register(data: RegisterRequest): Promise<AuthResponse> {
    const response = await apiClient.post<AuthResponse>('/register', data);
    return response.data;
  },

  /**
   * Login an existing user
   */
  async login(data: LoginRequest): Promise<AuthResponse> {
    const response = await apiClient.post<AuthResponse>('/login', data);
    return response.data;
  },

  /**
   * Verify JWT token
   */
  async verifyToken(): Promise<{ valid: boolean; user: any }> {
    const response = await apiClient.get('/verify');
    return response.data;
  },

  /**
   * Logout user (clear local storage)
   */
  logout(): void {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
  },

  /**
   * Get current user from local storage
   */
  getCurrentUser(): any | null {
    const userStr = localStorage.getItem('user');
    return userStr ? JSON.parse(userStr) : null;
  },

  /**
   * Check if user is authenticated
   */
  isAuthenticated(): boolean {
    return !!localStorage.getItem('token');
  },
};

// Chat Services

export const chatService = {
  /**
   * Ask a question to the chatbot
   */
  async ask(data: ChatRequest): Promise<ChatResponse> {
    const response = await apiClient.post<ChatResponse>('/ask', data);
    return response.data;
  },

  /**
   * Get conversation history
   */
  async getHistory(conversationId: number): Promise<ConversationHistoryResponse> {
    const response = await apiClient.get<ConversationHistoryResponse>(
      `/history/${conversationId}`
    );
    return response.data;
  },

  /**
   * Get all conversations for the user
   */
  async getConversations(): Promise<ConversationsResponse> {
    const response = await apiClient.get<ConversationsResponse>('/conversations');
    return response.data;
  },

  /**
   * Get RAG pipeline statistics
   */
  async getStats(): Promise<any> {
    const response = await apiClient.get('/stats');
    return response.data;
  },
};

// Export the axios instance for custom requests
export default apiClient;
