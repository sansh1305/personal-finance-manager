from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from models import db, Transaction, User, DEFAULT_CATEGORIES
from utils import token_required, validate_transaction_data, format_error_response

transactions_bp = Blueprint('transactions', __name__, url_prefix='/api/transactions')

@transactions_bp.route('/', methods=['GET'])
@token_required
def get_transactions(current_user):
    """Get all transactions for the current user"""
    try:
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        transaction_type = request.args.get('type')
        category = request.args.get('category')
        
        # Build query
        query = Transaction.query.filter_by(user_id=current_user.id)
        
        if transaction_type:
            query = query.filter_by(type=transaction_type)
        
        if category:
            query = query.filter_by(category=category)
        
        # Order by date descending and paginate
        transactions = query.order_by(Transaction.date.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'transactions': [t.to_dict() for t in transactions.items],
            'pagination': {
                'page': transactions.page,
                'pages': transactions.pages,
                'per_page': transactions.per_page,
                'total': transactions.total,
                'has_next': transactions.has_next,
                'has_prev': transactions.has_prev
            }
        }), 200
        
    except Exception as e:
        return jsonify({'message': 'Failed to fetch transactions', 'error': str(e)}), 500

@transactions_bp.route('/<int:transaction_id>', methods=['GET'])
@token_required
def get_transaction(current_user, transaction_id):
    """Get a specific transaction"""
    try:
        transaction = Transaction.query.filter_by(
            id=transaction_id, 
            user_id=current_user.id
        ).first()
        
        if not transaction:
            return jsonify({'message': 'Transaction not found'}), 404
        
        return jsonify({'transaction': transaction.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'message': 'Failed to fetch transaction', 'error': str(e)}), 500

@transactions_bp.route('/', methods=['POST'])
@token_required
def create_transaction(current_user):
    """Create a new transaction"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'message': 'No data provided'}), 400
        
        # Validate input data
        errors = validate_transaction_data(data)
        if errors:
            return jsonify(format_error_response(errors)), 400
        
        # Parse date
        date = datetime.utcnow()
        if data.get('date'):
            try:
                date = datetime.fromisoformat(data['date'].replace('Z', '+00:00'))
            except ValueError:
                try:
                    date = datetime.strptime(data['date'], '%Y-%m-%d')
                except ValueError:
                    return jsonify({'message': 'Invalid date format'}), 400
        
        # Create transaction
        transaction = Transaction(
            amount=float(data['amount']),
            category=data['category'],
            type=data['type'],
            description=data.get('description', ''),
            date=date,
            user_id=current_user.id
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Transaction created successfully',
            'transaction': transaction.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to create transaction', 'error': str(e)}), 500

@transactions_bp.route('/<int:transaction_id>', methods=['PUT'])
@token_required
def update_transaction(current_user, transaction_id):
    """Update an existing transaction"""
    try:
        transaction = Transaction.query.filter_by(
            id=transaction_id, 
            user_id=current_user.id
        ).first()
        
        if not transaction:
            return jsonify({'message': 'Transaction not found'}), 404
        
        data = request.get_json()
        if not data:
            return jsonify({'message': 'No data provided'}), 400
        
        # Validate input data
        errors = validate_transaction_data(data)
        if errors:
            return jsonify(format_error_response(errors)), 400
        
        # Update fields
        transaction.amount = float(data['amount'])
        transaction.category = data['category']
        transaction.type = data['type']
        transaction.description = data.get('description', '')
        
        if data.get('date'):
            try:
                transaction.date = datetime.fromisoformat(data['date'].replace('Z', '+00:00'))
            except ValueError:
                try:
                    transaction.date = datetime.strptime(data['date'], '%Y-%m-%d')
                except ValueError:
                    return jsonify({'message': 'Invalid date format'}), 400
        
        transaction.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Transaction updated successfully',
            'transaction': transaction.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to update transaction', 'error': str(e)}), 500

@transactions_bp.route('/<int:transaction_id>', methods=['DELETE'])
@token_required
def delete_transaction(current_user, transaction_id):
    """Delete a transaction"""
    try:
        transaction = Transaction.query.filter_by(
            id=transaction_id, 
            user_id=current_user.id
        ).first()
        
        if not transaction:
            return jsonify({'message': 'Transaction not found'}), 404
        
        db.session.delete(transaction)
        db.session.commit()
        
        return jsonify({'message': 'Transaction deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to delete transaction', 'error': str(e)}), 500

@transactions_bp.route('/summary', methods=['GET'])
@token_required
def get_summary(current_user):
    """Get financial summary for the current user"""
    try:
        # Get date range from query parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Build base query
        query = Transaction.query.filter_by(user_id=current_user.id)
        
        if start_date:
            try:
                start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                query = query.filter(Transaction.date >= start_dt)
            except ValueError:
                try:
                    start_dt = datetime.strptime(start_date, '%Y-%m-%d')
                    query = query.filter(Transaction.date >= start_dt)
                except ValueError:
                    return jsonify({'message': 'Invalid start_date format'}), 400
        
        if end_date:
            try:
                end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                query = query.filter(Transaction.date <= end_dt)
            except ValueError:
                try:
                    end_dt = datetime.strptime(end_date, '%Y-%m-%d')
                    query = query.filter(Transaction.date <= end_dt)
                except ValueError:
                    return jsonify({'message': 'Invalid end_date format'}), 400
        
        # Calculate totals
        income_query = query.filter_by(type='Income')
        expense_query = query.filter_by(type='Expense')
        
        total_income = db.session.query(db.func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == 'Income'
        ).scalar() or 0
        
        total_expenses = db.session.query(db.func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == 'Expense'
        ).scalar() or 0
        
        savings = total_income - total_expenses
        
        # Expenses by category
        expense_by_category = db.session.query(
            Transaction.category, 
            db.func.sum(Transaction.amount).label('total')
        ).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == 'Expense'
        ).group_by(Transaction.category).all()
        
        expenses_by_category = [
            {'category': r[0], 'amount': float(r[1])} 
            for r in expense_by_category
        ]
        
        # Income by category
        income_by_category = db.session.query(
            Transaction.category, 
            db.func.sum(Transaction.amount).label('total')
        ).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == 'Income'
        ).group_by(Transaction.category).all()
        
        income_by_category = [
            {'category': r[0], 'amount': float(r[1])} 
            for r in income_by_category
        ]
        
        return jsonify({
            'summary': {
                'total_income': float(total_income),
                'total_expenses': float(total_expenses),
                'savings': float(savings),
                'expenses_by_category': expenses_by_category,
                'income_by_category': income_by_category
            }
        }), 200
        
    except Exception as e:
        return jsonify({'message': 'Failed to get summary', 'error': str(e)}), 500

@transactions_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get available transaction categories"""
    return jsonify({'categories': DEFAULT_CATEGORIES}), 200
