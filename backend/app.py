"""
Main Flask application for Actual Chatbot.
Integrates authentication, chat, and RAG pipeline.
"""

import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv

# Import blueprints
from auth import auth_bp
from chat import chat_bp

# Import initialization functions
from database import initialize_database
from rag_pipeline import initialize_rag_pipeline

# Load environment variables
load_dotenv()

# Create Flask app
app = Flask(__name__)

# Configuration
app.config['JSON_SORT_KEYS'] = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max request size

# CORS Configuration
CORS(app, resources={
    r"/api/*": {
        "origins": os.getenv('CORS_ORIGINS', '*').split(','),
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Rate Limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(chat_bp)


@app.route('/')
def index():
    """Root endpoint with API information."""
    return jsonify({
        'name': 'Actual Chatbot API',
        'version': '1.0.0',
        'description': 'RAG-powered chatbot for Actual platform',
        'endpoints': {
            'auth': {
                'POST /api/register': 'Register a new user',
                'POST /api/login': 'Login with existing account',
                'GET /api/verify': 'Verify JWT token'
            },
            'chat': {
                'POST /api/ask': 'Ask a question to the chatbot',
                'GET /api/history/<conversation_id>': 'Get conversation history',
                'GET /api/conversations': 'List all user conversations',
                'GET /api/stats': 'Get RAG pipeline statistics',
                'GET /api/health': 'Health check'
            }
        },
        'documentation': 'See README.md for detailed API documentation'
    }), 200


@app.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'actual-chatbot-api'
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        'error': 'Not found',
        'message': 'The requested resource was not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        'error': 'Internal server error',
        'message': 'An unexpected error occurred'
    }), 500


@app.errorhandler(429)
def ratelimit_handler(e):
    """Handle rate limit exceeded errors."""
    return jsonify({
        'error': 'Rate limit exceeded',
        'message': f'You have exceeded the rate limit: {e.description}'
    }), 429


def initialize_app():
    """
    Initialize the application.
    - Initialize database tables
    - Initialize RAG pipeline
    """
    print("=" * 60)
    print("🚀 Starting Actual Chatbot API")
    print("=" * 60)

    # Initialize database
    try:
        print("\n📊 Initializing database...")
        initialize_database()
    except Exception as e:
        print(f"⚠️  Database initialization warning: {e}")
        print("Continuing anyway - database might already be initialized")

    # Initialize RAG pipeline
    try:
        print("\n🤖 Initializing RAG pipeline...")
        initialize_rag_pipeline()
    except Exception as e:
        print(f"❌ RAG initialization error: {e}")
        print("⚠️  Application will start but RAG features may not work")

    print("\n" + "=" * 60)
    print("✅ Application initialized successfully")
    print("=" * 60)


if __name__ == '__main__':
    # Initialize app on startup
    initialize_app()

    # Get configuration from environment
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

    # Start Flask server
    print(f"\n🌐 Starting server on {host}:{port}")
    print(f"🔧 Debug mode: {debug}")
    print("\n" + "=" * 60 + "\n")

    app.run(
        host=host,
        port=port,
        debug=debug
    )
