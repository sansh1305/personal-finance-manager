from functools import wraps
from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from models import User

def token_required(f):
    """Decorator to require JWT token for protected routes"""
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            current_user = User.query.get(current_user_id)
            
            if not current_user or not current_user.is_active:
                return jsonify({'message': 'Invalid or inactive user'}), 401
                
            return f(current_user, *args, **kwargs)
        except Exception as e:
            return jsonify({'message': 'Token is missing or invalid', 'error': str(e)}), 401
    
    return decorated

def get_current_user():
    """Get current user from JWT token"""
    try:
        verify_jwt_in_request()
        current_user_id = get_jwt_identity()
        return User.query.get(current_user_id)
    except:
        return None

def validate_transaction_data(data):
    """Validate transaction data"""
    errors = []
    
    # Check required fields
    if not data.get('amount'):
        errors.append('Amount is required')
    else:
        try:
            amount = float(data['amount'])
            if amount <= 0:
                errors.append('Amount must be positive')
        except ValueError:
            errors.append('Amount must be a valid number')
    
    if not data.get('category'):
        errors.append('Category is required')
    
    if not data.get('type'):
        errors.append('Type is required')
    elif data['type'] not in ['Income', 'Expense']:
        errors.append('Type must be either "Income" or "Expense"')
    
    return errors

def validate_user_data(data, require_email=True):
    """Validate user registration/login data"""
    errors = []
    
    if not data.get('username'):
        errors.append('Username is required')
    elif len(data['username']) < 3:
        errors.append('Username must be at least 3 characters long')
    
    if require_email:
        if not data.get('email'):
            errors.append('Email is required')
        elif '@' not in data['email']:
            errors.append('Invalid email format')
    
    if not data.get('password'):
        errors.append('Password is required')
    elif len(data['password']) < 6:
        errors.append('Password must be at least 6 characters long')
    
    return errors

def format_error_response(errors):
    """Format validation errors for API response"""
    return {
        'message': 'Validation failed',
        'errors': errors
    }
