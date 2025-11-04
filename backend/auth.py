"""
Authentication blueprint for user registration, login, and JWT token management.
"""

import os
from datetime import datetime, timedelta
from functools import wraps
from typing import Optional, Tuple

import bcrypt
import jwt
from flask import Blueprint, request, jsonify
from pydantic import ValidationError

from database import create_user, get_user_by_email, get_user_by_id
from models.auth import RegisterRequest, LoginRequest, AuthResponse, UserResponse

# Create blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/api')

# JWT Configuration
JWT_SECRET = os.getenv('JWT_SECRET', 'your-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24


def hash_password(password: str) -> str:
    """Hash a password using bcrypt with salt rounds of 12."""
    salt = bcrypt.gensalt(rounds=12)
    password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
    return password_hash.decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(
        password.encode('utf-8'),
        password_hash.encode('utf-8')
    )


def generate_jwt_token(user_id: int) -> str:
    """Generate a JWT token for a user."""
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
        'iat': datetime.utcnow()
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token


def decode_jwt_token(token: str) -> Optional[int]:
    """
    Decode a JWT token and return the user_id.
    Returns None if token is invalid or expired.
    """
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload.get('user_id')
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def token_required(f):
    """
    Decorator to protect routes that require authentication.
    Extracts user_id from JWT token and passes it to the route function.

    Usage:
        @auth_bp.route('/protected')
        @token_required
        def protected_route(user_id):
            return jsonify({'user_id': user_id})
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # Get token from Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                # Format: "Bearer <token>"
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({'error': 'Invalid token format'}), 401

        if not token:
            return jsonify({'error': 'Authentication token is missing'}), 401

        # Decode token
        user_id = decode_jwt_token(token)
        if user_id is None:
            return jsonify({'error': 'Token is invalid or expired'}), 401

        # Verify user exists
        user = get_user_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 401

        # Pass user_id to the route function
        return f(user_id, *args, **kwargs)

    return decorated


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user.

    Request Body:
        {
            "email": "user@example.com",
            "password": "password123",
            "display_name": "John Doe"
        }

    Returns:
        201: User created successfully with JWT token
        400: Validation error or user already exists
        500: Server error
    """
    try:
        # Validate request data
        data = RegisterRequest(**request.json)

        # Check if user already exists
        existing_user = get_user_by_email(data.email)
        if existing_user:
            return jsonify({'error': 'User with this email already exists'}), 400

        # Hash password
        password_hash = hash_password(data.password)

        # Create user
        user = create_user(
            email=data.email,
            password_hash=password_hash,
            display_name=data.display_name
        )

        # Generate JWT token
        token = generate_jwt_token(user['id'])

        # Prepare response
        response = AuthResponse(
            user=UserResponse(**user),
            token=token
        )

        return jsonify(response.model_dump()), 201

    except ValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login an existing user.

    Request Body:
        {
            "email": "user@example.com",
            "password": "password123"
        }

    Returns:
        200: Login successful with JWT token
        400: Validation error
        401: Invalid credentials
        500: Server error
    """
    try:
        # Validate request data
        data = LoginRequest(**request.json)

        # Get user by email
        user = get_user_by_email(data.email)
        if not user:
            return jsonify({'error': 'Invalid email or password'}), 401

        # Verify password
        if not verify_password(data.password, user['password_hash']):
            return jsonify({'error': 'Invalid email or password'}), 401

        # Generate JWT token
        token = generate_jwt_token(user['id'])

        # Remove password_hash from user data
        user_data = {k: v for k, v in user.items() if k != 'password_hash'}

        # Prepare response
        response = AuthResponse(
            user=UserResponse(**user_data),
            token=token
        )

        return jsonify(response.model_dump()), 200

    except ValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@auth_bp.route('/verify', methods=['GET'])
@token_required
def verify_token(user_id):
    """
    Verify if a token is valid.
    Protected route that requires authentication.

    Returns:
        200: Token is valid with user data
        401: Token is invalid or expired
    """
    try:
        user = get_user_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 401

        return jsonify({
            'valid': True,
            'user': UserResponse(**user).model_dump()
        }), 200

    except Exception as e:
        print(f"Token verification error: {e}")
        return jsonify({'error': 'Internal server error'}), 500
