from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
import os
import logging
from models import db, Chat, ChatMessage, User, Transaction
from utils import token_required, format_error_response

chat_bp = Blueprint('chat', __name__, url_prefix='/api/chat')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Lazy import of model manager
kuvera_model = None

def get_model_manager():
    """Get the model manager instance (lazy loading)"""
    global kuvera_model
    if kuvera_model is None:
        try:
            from model_manager import kuvera_model as model
            kuvera_model = model
        except Exception as e:
            logger.error(f"Error importing model manager: {e}")
            kuvera_model = None
    return kuvera_model

def get_user_financial_context(user_id):
    """Get user's financial data for context"""
    try:
        # Get recent transactions
        recent_transactions = Transaction.query.filter_by(user_id=user_id)\
            .order_by(Transaction.date.desc()).limit(10).all()
        
        # Calculate summary
        total_income = db.session.query(db.func.sum(Transaction.amount))\
            .filter(Transaction.user_id == user_id, Transaction.type == 'Income').scalar() or 0
        
        total_expenses = db.session.query(db.func.sum(Transaction.amount))\
            .filter(Transaction.user_id == user_id, Transaction.type == 'Expense').scalar() or 0
        
        # Get expense categories
        expense_categories = db.session.query(
            Transaction.category, 
            db.func.sum(Transaction.amount).label('total')
        ).filter(
            Transaction.user_id == user_id, 
            Transaction.type == 'Expense'
        ).group_by(Transaction.category).all()
        
        context = {
            'total_income': float(total_income),
            'total_expenses': float(total_expenses),
            'savings': float(total_income - total_expenses),
            'recent_transactions': [t.to_dict() for t in recent_transactions],
            'expense_categories': [{'category': cat, 'amount': float(amt)} for cat, amt in expense_categories]
        }
        
        return context
    except Exception as e:
        print(f"Error getting user context: {e}")
        return {}


def call_kuvera_model(user_message, user_context):
    """Call the local Kuvera model for text generation"""
    try:
        model_manager = get_model_manager()
        if model_manager is None:
            return "I apologize, but I'm currently unable to access my AI capabilities. Please try again later."
        
        logger.info(f"Generating response for message: {user_message[:50]}...")
        response = model_manager.generate_response(user_message, user_context)
        logger.info("Response generated successfully")
        return response
    except Exception as e:
        logger.error(f"Error calling Kuvera model: {e}")
        return "I apologize, but I encountered an error while processing your request. Please try again."

@chat_bp.route('/chats', methods=['GET'])
@token_required
def get_chats(current_user):
    """Get all chats for the current user"""
    try:
        chats = Chat.query.filter_by(user_id=current_user.id)\
            .order_by(Chat.updated_at.desc()).all()
        
        return jsonify({
            'chats': [chat.to_dict() for chat in chats]
        }), 200
        
    except Exception as e:
        return jsonify({'message': 'Failed to fetch chats', 'error': str(e)}), 500

@chat_bp.route('/chats', methods=['POST'])
@token_required
def create_chat(current_user):
    """Create a new chat"""
    try:
        data = request.get_json()
        title = data.get('title', 'New Chat')
        
        chat = Chat(
            title=title,
            user_id=current_user.id
        )
        
        db.session.add(chat)
        db.session.commit()
        
        return jsonify({
            'message': 'Chat created successfully',
            'chat': chat.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to create chat', 'error': str(e)}), 500

@chat_bp.route('/chats/<int:chat_id>', methods=['GET'])
@token_required
def get_chat(current_user, chat_id):
    """Get a specific chat with messages"""
    try:
        chat = Chat.query.filter_by(id=chat_id, user_id=current_user.id).first()
        
        if not chat:
            return jsonify({'message': 'Chat not found'}), 404
        
        messages = ChatMessage.query.filter_by(chat_id=chat_id)\
            .order_by(ChatMessage.timestamp.asc()).all()
        
        chat_data = chat.to_dict()
        chat_data['messages'] = [msg.to_dict() for msg in messages]
        
        return jsonify({
            'chat': chat_data
        }), 200
        
    except Exception as e:
        return jsonify({'message': 'Failed to fetch chat', 'error': str(e)}), 500

@chat_bp.route('/chats/<int:chat_id>', methods=['PUT'])
@token_required
def update_chat(current_user, chat_id):
    """Update chat title"""
    try:
        chat = Chat.query.filter_by(id=chat_id, user_id=current_user.id).first()
        
        if not chat:
            return jsonify({'message': 'Chat not found'}), 404
        
        data = request.get_json()
        if 'title' in data:
            chat.title = data['title']
            chat.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Chat updated successfully',
            'chat': chat.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to update chat', 'error': str(e)}), 500

@chat_bp.route('/chats/<int:chat_id>', methods=['DELETE'])
@token_required
def delete_chat(current_user, chat_id):
    """Delete a chat"""
    try:
        chat = Chat.query.filter_by(id=chat_id, user_id=current_user.id).first()
        
        if not chat:
            return jsonify({'message': 'Chat not found'}), 404
        
        db.session.delete(chat)
        db.session.commit()
        
        return jsonify({'message': 'Chat deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to delete chat', 'error': str(e)}), 500

@chat_bp.route('/chats/<int:chat_id>/messages', methods=['POST'])
@token_required
def send_message(current_user, chat_id):
    """Send a message in a chat"""
    try:
        chat = Chat.query.filter_by(id=chat_id, user_id=current_user.id).first()
        
        if not chat:
            return jsonify({'message': 'Chat not found'}), 404
        
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'message': 'Message cannot be empty'}), 400
        
        # Save user message
        user_msg = ChatMessage(
            content=user_message,
            sender='user',
            chat_id=chat_id
        )
        db.session.add(user_msg)
        
        # Update chat timestamp
        chat.updated_at = datetime.utcnow()
        
        # Generate title from first message if it's the first message
        if len(chat.messages) == 0:
            chat.title = user_message[:50] + ('...' if len(user_message) > 50 else '')
        
        db.session.commit()
        
        # Get user's financial context
        user_context = get_user_financial_context(current_user.id)
        
        # Call Kuvera model
        bot_response = call_kuvera_model(user_message, user_context)
        
        # Save bot response
        bot_msg = ChatMessage(
            content=bot_response,
            sender='bot',
            chat_id=chat_id
        )
        db.session.add(bot_msg)
        db.session.commit()
        
        return jsonify({
            'message': 'Message sent successfully',
            'user_message': user_msg.to_dict(),
            'bot_response': bot_msg.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to send message', 'error': str(e)}), 500

@chat_bp.route('/health', methods=['GET'])
def health_check():
    """Health check for chat service"""
    try:
        model_manager = get_model_manager()
        if model_manager:
            model_info = model_manager.get_model_info()
        else:
            model_info = {
                "model_name": "Kuvera-8B-qwen3",
                "device": "unknown",
                "is_loaded": False,
                "cuda_available": False,
                "load_error": "Model manager not available"
            }
        
        return jsonify({
            'status': 'healthy',
            'message': 'Chat service is running',
            'model_info': model_info
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'healthy',
            'message': 'Chat service is running',
            'model_info': {
                "model_name": "Kuvera-8B-qwen3",
                "device": "unknown",
                "is_loaded": False,
                "cuda_available": False,
                "load_error": str(e)
            }
        }), 200
