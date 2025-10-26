import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from config import config
from models import db, User, Transaction, Chat, ChatMessage, DEFAULT_CATEGORIES
from routes.auth import auth_bp
from routes.transactions import transactions_bp
from routes.chat import chat_bp

def create_app(config_name=None):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    config_name = config_name or os.environ.get('FLASK_ENV', 'default')
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    CORS(app, origins=['http://localhost:3000', 'http://127.0.0.1:3000'])
    JWTManager(app)
    Migrate(app, db)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(chat_bp)
    
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({'status': 'healthy', 'message': 'Personal Finance Manager API is running'})
    
    # Legacy endpoints for backward compatibility (if needed)
    @app.route('/api/categories', methods=['GET'])
    def get_categories_legacy():
        return jsonify(DEFAULT_CATEGORIES)
    
    @app.route('/api/summary', methods=['GET'])
    def summary_legacy():
        """Legacy summary endpoint - requires authentication in new version"""
        # This endpoint is kept for backward compatibility
        # In production, you might want to remove this or add authentication
        total_income = db.session.query(db.func.sum(Transaction.amount)).filter(Transaction.type == 'Income').scalar() or 0
        total_expenses = db.session.query(db.func.sum(Transaction.amount)).filter(Transaction.type == 'Expense').scalar() or 0
        savings = total_income - total_expenses
        
        rows = db.session.query(Transaction.category, db.func.sum(Transaction.amount).label('total'))\
            .filter(Transaction.type == 'Expense')\
            .group_by(Transaction.category).all()
        by_category = [{'category': r[0], 'amount': float(r[1])} for r in rows]
        
        return jsonify({
            'income': float(total_income),
            'expenses': float(total_expenses),
            'savings': float(savings),
            'expensesByCategory': by_category
        })
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'message': 'Resource not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({'message': 'Internal server error'}), 500
    
    return app

# Create the app instance
app = create_app()

if __name__ == '__main__':
    # Ensure database tables exist
    with app.app_context():
        db.create_all()
        
        # Create a default admin user if none exists
        if User.query.count() == 0:
            admin_user = User(
                username='admin',
                email='admin@example.com'
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            db.session.commit()
            print("Default admin user created: username='admin', password='admin123'")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
