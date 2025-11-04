"""
Chat blueprint for handling chatbot interactions with RAG pipeline.
"""

from flask import Blueprint, request, jsonify
from pydantic import ValidationError

from auth import token_required
from database import (
    create_conversation,
    create_message,
    get_conversation_messages,
    get_user_conversations,
    verify_conversation_ownership
)
from models.chat import (
    ChatRequest,
    ChatResponse,
    ConversationHistoryResponse,
    MessageResponse,
    ConversationsResponse,
    ConversationListItem
)
from rag_pipeline import query_rag, get_rag_stats

# Create blueprint
chat_bp = Blueprint('chat', __name__, url_prefix='/api')


@chat_bp.route('/ask', methods=['POST'])
@token_required
def ask_question(user_id):
    """
    Ask a question to the chatbot.

    Requires authentication via JWT token.

    Request Body:
        {
            "question": "What is Actual?",
            "conversation_id": 1  // Optional
        }

    Returns:
        200: Answer with conversation_id and message_id
        400: Validation error
        403: Forbidden (conversation doesn't belong to user)
        500: Server error
    """
    try:
        # Validate request
        data = ChatRequest(**request.json)

        # Get or create conversation
        conversation_id = data.conversation_id
        if conversation_id is None:
            # Create new conversation
            conversation_id = create_conversation(user_id)
            print(f"✨ Created new conversation {conversation_id} for user {user_id}")
        else:
            # Verify conversation belongs to user
            if not verify_conversation_ownership(conversation_id, user_id):
                return jsonify({
                    'error': 'Forbidden: Conversation does not belong to user'
                }), 403

        # Save user message
        user_message_id = create_message(
            conversation_id=conversation_id,
            sender='user',
            content=data.question
        )
        print(f"💬 User message {user_message_id} saved")

        # Query RAG pipeline
        try:
            answer = query_rag(data.question)
        except Exception as e:
            print(f"❌ RAG query error: {e}")
            answer = (
                "Je suis désolé, je rencontre des difficultés techniques. "
                "Veuillez réessayer dans quelques instants."
            )

        # Save bot response
        bot_message_id = create_message(
            conversation_id=conversation_id,
            sender='bot',
            content=answer
        )
        print(f"🤖 Bot message {bot_message_id} saved")

        # Prepare response
        response = ChatResponse(
            answer=answer,
            conversation_id=conversation_id,
            message_id=bot_message_id
        )

        return jsonify(response.model_dump()), 200

    except ValidationError as e:
        return jsonify({
            'error': 'Validation error',
            'details': e.errors()
        }), 400
    except Exception as e:
        print(f"❌ Ask error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@chat_bp.route('/history/<int:conversation_id>', methods=['GET'])
@token_required
def get_conversation_history(user_id, conversation_id):
    """
    Get the message history for a conversation.

    Requires authentication via JWT token.

    Path Parameters:
        conversation_id: ID of the conversation

    Returns:
        200: Conversation history with all messages
        403: Forbidden (conversation doesn't belong to user)
        404: Conversation not found
        500: Server error
    """
    try:
        # Verify conversation belongs to user
        if not verify_conversation_ownership(conversation_id, user_id):
            return jsonify({
                'error': 'Forbidden: Conversation does not belong to user'
            }), 403

        # Get messages
        messages = get_conversation_messages(conversation_id)

        if not messages and conversation_id > 0:
            # Conversation exists but has no messages yet
            # This is valid - return empty list
            pass

        # Prepare response
        response = ConversationHistoryResponse(
            conversation_id=conversation_id,
            messages=[MessageResponse(**msg) for msg in messages]
        )

        return jsonify(response.model_dump()), 200

    except Exception as e:
        print(f"❌ Get history error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@chat_bp.route('/conversations', methods=['GET'])
@token_required
def list_conversations(user_id):
    """
    List all conversations for the authenticated user.

    Requires authentication via JWT token.

    Returns:
        200: List of conversations with last message preview
        500: Server error
    """
    try:
        # Get conversations
        conversations = get_user_conversations(user_id)

        # Prepare response
        response = ConversationsResponse(
            conversations=[ConversationListItem(**conv) for conv in conversations]
        )

        return jsonify(response.model_dump()), 200

    except Exception as e:
        print(f"❌ List conversations error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@chat_bp.route('/stats', methods=['GET'])
@token_required
def get_stats(user_id):
    """
    Get RAG pipeline statistics.

    Requires authentication via JWT token.

    Returns:
        200: RAG statistics
        500: Server error
    """
    try:
        stats = get_rag_stats()
        return jsonify(stats), 200
    except Exception as e:
        print(f"❌ Get stats error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@chat_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint (no authentication required).

    Returns:
        200: Service is healthy
    """
    try:
        rag_stats = get_rag_stats()
        return jsonify({
            'status': 'healthy',
            'rag_initialized': rag_stats['initialized']
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500
