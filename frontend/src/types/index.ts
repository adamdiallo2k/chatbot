// User and Authentication Types

export interface User {
  id: number;
  email: string;
  display_name: string;
  created_at: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  display_name: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface AuthResponse {
  user: User;
  token: string;
}

// Chat and Message Types

export interface Message {
  id: number;
  conversation_id: number;
  sender: 'user' | 'bot';
  content: string;
  created_at: string;
}

export interface ChatRequest {
  question: string;
  conversation_id?: number;
}

export interface ChatResponse {
  answer: string;
  conversation_id: number;
  message_id: number;
}

export interface ConversationHistoryResponse {
  conversation_id: number;
  messages: Message[];
}

export interface Conversation {
  id: number;
  created_at: string;
  last_message: string | null;
}

export interface ConversationsResponse {
  conversations: Conversation[];
}

// API Error Response

export interface ApiError {
  error: string;
  details?: any;
}
