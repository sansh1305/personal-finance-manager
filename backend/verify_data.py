#!/usr/bin/env python3
"""
Script to verify the seeded data in the Personal Finance Manager database.
"""

import os
import sys

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db, User, Transaction

def verify_data():
    """Verify the seeded data"""
    print("Verifying seeded data...")
    
    # Create Flask app
    app = create_app('development')
    
    with app.app_context():
        # Count users
        user_count = User.query.count()
        print(f"Total users: {user_count}")
        
        # Count transactions
        transaction_count = Transaction.query.count()
        print(f"Total transactions: {transaction_count}")
        
        # List all users with their transaction counts
        print("\nUser details:")
        users = User.query.all()
        for user in users:
            user_transactions = Transaction.query.filter_by(user_id=user.id).count()
            income_count = Transaction.query.filter_by(user_id=user.id, type='Income').count()
            expense_count = Transaction.query.filter_by(user_id=user.id, type='Expense').count()
            
            total_income = db.session.query(db.func.sum(Transaction.amount)).filter(
                Transaction.user_id == user.id, Transaction.type == 'Income'
            ).scalar() or 0
            
            total_expenses = db.session.query(db.func.sum(Transaction.amount)).filter(
                Transaction.user_id == user.id, Transaction.type == 'Expense'
            ).scalar() or 0
            
            savings = total_income - total_expenses
            
            print(f"  - {user.username} ({user.email})")
            print(f"    Transactions: {user_transactions} (Income: {income_count}, Expenses: {expense_count})")
            print(f"    Financial: Income: ${total_income:.2f}, Expenses: ${total_expenses:.2f}, Savings: ${savings:.2f}")
            print()
        
        # Show some sample transactions
        print("Sample transactions:")
        sample_transactions = Transaction.query.limit(10).all()
        for tx in sample_transactions:
            user = User.query.get(tx.user_id)
            print(f"  - {user.username}: {tx.type} ${tx.amount:.2f} - {tx.category} ({tx.date.strftime('%Y-%m-%d')})")
        
        print(f"\nData verification completed!")

if __name__ == '__main__':
    verify_data()
