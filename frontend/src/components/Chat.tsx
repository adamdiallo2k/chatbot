import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { authService, chatService } from '../services/api';
import type { Message, Conversation } from '../types';

const Chat: React.FC = () => {
  const navigate = useNavigate();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [currentConversationId, setCurrentConversationId] = useState<number | null>(null);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [showSidebar, setShowSidebar] = useState(true);
  const [user, setUser] = useState<any>(null);

  useEffect(() => {
    // Check authentication
    if (!authService.isAuthenticated()) {
      navigate('/login');
      return;
    }

    // Load user data
    const userData = authService.getCurrentUser();
    setUser(userData);

    // Load conversations
    loadConversations();
  }, [navigate]);

  useEffect(() => {
    // Auto-scroll to bottom when messages change
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadConversations = async () => {
    try {
      const response = await chatService.getConversations();
      setConversations(response.conversations);
    } catch (err) {
      console.error('Error loading conversations:', err);
    }
  };

  const loadConversation = async (conversationId: number) => {
    try {
      const response = await chatService.getHistory(conversationId);
      setMessages(response.messages);
      setCurrentConversationId(conversationId);
    } catch (err) {
      console.error('Error loading conversation:', err);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim() || loading) return;

    setLoading(true);

    // Add user message to UI immediately
    const userMessage: Message = {
      id: Date.now(),
      conversation_id: currentConversationId || 0,
      sender: 'user',
      content: question,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setQuestion('');

    try {
      const response = await chatService.ask({
        question: userMessage.content,
        conversation_id: currentConversationId || undefined,
      });

      // Update conversation ID if this was a new conversation
      if (!currentConversationId) {
        setCurrentConversationId(response.conversation_id);
        loadConversations(); // Refresh conversation list
      }

      // Add bot response to UI
      const botMessage: Message = {
        id: response.message_id,
        conversation_id: response.conversation_id,
        sender: 'bot',
        content: response.answer,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, botMessage]);
    } catch (err) {
      console.error('Error asking question:', err);
      // Add error message
      const errorMessage: Message = {
        id: Date.now(),
        conversation_id: currentConversationId || 0,
        sender: 'bot',
        content: "Désolé, une erreur s'est produite. Veuillez réessayer.",
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleNewConversation = () => {
    setMessages([]);
    setCurrentConversationId(null);
  };

  const handleLogout = () => {
    authService.logout();
    navigate('/login');
  };

  return (
    <div className="flex h-screen bg-actual-background">
      {/* Sidebar */}
      <div
        className={`${
          showSidebar ? 'w-64' : 'w-0'
        } bg-white border-r border-gray-200 transition-all duration-300 overflow-hidden`}
      >
        <div className="p-4 border-b border-gray-200">
          <h2 className="text-lg font-bold text-actual-primary">Actual Chatbot</h2>
          {user && (
            <p className="text-sm text-actual-text-secondary mt-1">{user.display_name}</p>
          )}
        </div>

        <div className="p-4">
          <button onClick={handleNewConversation} className="btn-primary w-full text-sm">
            Nouvelle conversation
          </button>
        </div>

        <div className="overflow-y-auto" style={{ maxHeight: 'calc(100vh - 200px)' }}>
          {conversations.map((conv) => (
            <button
              key={conv.id}
              onClick={() => loadConversation(conv.id)}
              className={`w-full text-left p-4 hover:bg-gray-50 border-b border-gray-100 ${
                currentConversationId === conv.id ? 'bg-gray-50' : ''
              }`}
            >
              <p className="text-sm text-actual-text-secondary">
                {new Date(conv.created_at).toLocaleDateString('fr-FR')}
              </p>
              {conv.last_message && (
                <p className="text-sm text-actual-text-primary truncate mt-1">
                  {conv.last_message}
                </p>
              )}
            </button>
          ))}
        </div>

        <div className="absolute bottom-0 w-64 p-4 border-t border-gray-200 bg-white">
          <button onClick={handleLogout} className="btn-secondary w-full text-sm">
            Déconnexion
          </button>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-white border-b border-gray-200 p-4 flex items-center">
          <button
            onClick={() => setShowSidebar(!showSidebar)}
            className="mr-4 text-actual-text-secondary hover:text-actual-primary"
          >
            <svg
              className="w-6 h-6"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4 6h16M4 12h16M4 18h16"
              />
            </svg>
          </button>
          <h1 className="text-lg font-semibold">
            {currentConversationId ? 'Conversation' : 'Nouvelle conversation'}
          </h1>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center text-actual-text-secondary mt-10">
              <p className="text-lg mb-2">Bienvenue sur Actual Chatbot!</p>
              <p>Posez une question pour commencer.</p>
            </div>
          )}

          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-2xl px-4 py-2 rounded-lg ${
                  msg.sender === 'user'
                    ? 'bg-actual-primary text-white'
                    : 'bg-white border border-gray-200'
                }`}
              >
                <p className="whitespace-pre-wrap">{msg.content}</p>
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex justify-start">
              <div className="bg-white border border-gray-200 px-4 py-2 rounded-lg">
                <p className="text-actual-text-secondary">En train d'écrire...</p>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="bg-white border-t border-gray-200 p-4">
          <form onSubmit={handleSubmit} className="flex gap-2">
            <input
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Posez votre question..."
              className="input-field flex-1"
              disabled={loading}
            />
            <button type="submit" disabled={loading || !question.trim()} className="btn-primary">
              Envoyer
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default Chat;
