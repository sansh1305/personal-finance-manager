#!/usr/bin/env python3
"""
Script to insert temporary/sample data into the Personal Finance Manager database.
This script creates sample users and transactions for testing purposes.
"""

import os
import sys
from datetime import datetime, timedelta
import random

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db, User, Transaction, DEFAULT_CATEGORIES

def create_sample_users():
    """Create sample users"""
    users_data = [
        {
            'username': 'john_doe',
            'email': 'john.doe@example.com',
            'password': 'password123'
        },
        {
            'username': 'jane_smith',
            'email': 'jane.smith@example.com',
            'password': 'password123'
        },
        {
            'username': 'mike_wilson',
            'email': 'mike.wilson@example.com',
            'password': 'password123'
        },
        {
            'username': 'sarah_jones',
            'email': 'sarah.jones@example.com',
            'password': 'password123'
        },
        {
            'username': 'demo_user',
            'email': 'demo@example.com',
            'password': 'demo123'
        }
    ]
    
    users = []
    for user_data in users_data:
        # Check if user already exists
        existing_user = User.query.filter_by(username=user_data['username']).first()
        if existing_user:
            print(f"User '{user_data['username']}' already exists, skipping...")
            users.append(existing_user)
            continue
            
        user = User(
            username=user_data['username'],
            email=user_data['email']
        )
        user.set_password(user_data['password'])
        users.append(user)
        db.session.add(user)
        print(f"Created user: {user_data['username']}")
    
    return users

def create_sample_transactions(users):
    """Create sample transactions for users"""
    income_categories = ['Salary / Wages', 'Freelance', 'Investment', 'Gift']
    expense_categories = ['Food & Dining', 'Rent / Mortgage', 'Utilities', 'Transportation', 
                         'Healthcare', 'Education', 'Groceries', 'Entertainment', 
                         'Shopping', 'Travel', 'Subscriptions']
    
    transactions = []
    
    for user in users:
        print(f"Creating transactions for user: {user.username}")
        
        # Create transactions for the last 3 months
        start_date = datetime.now() - timedelta(days=90)
        
        # Monthly salary (Income)
        for month in range(3):
            salary_date = start_date + timedelta(days=month * 30)
            salary = Transaction(
                amount=random.uniform(3000, 8000),
                category='Salary / Wages',
                type='Income',
                description=f'Monthly salary - {salary_date.strftime("%B %Y")}',
                date=salary_date,
                user_id=user.id
            )
            transactions.append(salary)
            db.session.add(salary)
        
        # Random income transactions
        for _ in range(random.randint(2, 5)):
            income_date = start_date + timedelta(days=random.randint(0, 90))
            income = Transaction(
                amount=random.uniform(100, 2000),
                category=random.choice(income_categories),
                type='Income',
                description=f'Additional income - {random.choice(["Freelance work", "Investment return", "Gift received", "Bonus"])}',
                date=income_date,
                user_id=user.id
            )
            transactions.append(income)
            db.session.add(income)
        
        # Random expense transactions
        for _ in range(random.randint(15, 30)):
            expense_date = start_date + timedelta(days=random.randint(0, 90))
            expense = Transaction(
                amount=random.uniform(5, 500),
                category=random.choice(expense_categories),
                type='Expense',
                description=f'Expense - {random.choice(["Daily purchase", "Monthly bill", "Shopping", "Entertainment", "Transportation"])}',
                date=expense_date,
                user_id=user.id
            )
            transactions.append(expense)
            db.session.add(expense)
        
        # Specific recurring expenses
        recurring_expenses = [
            {'category': 'Rent / Mortgage', 'amount': random.uniform(800, 2000), 'description': 'Monthly rent'},
            {'category': 'Utilities', 'amount': random.uniform(100, 300), 'description': 'Electricity bill'},
            {'category': 'Groceries', 'amount': random.uniform(200, 500), 'description': 'Weekly groceries'},
            {'category': 'Transportation', 'amount': random.uniform(50, 200), 'description': 'Gas/Transportation'},
            {'category': 'Subscriptions', 'amount': random.uniform(10, 50), 'description': 'Netflix/Spotify subscription'}
        ]
        
        for expense_data in recurring_expenses:
            for month in range(3):
                expense_date = start_date + timedelta(days=month * 30 + random.randint(0, 5))
                expense = Transaction(
                    amount=expense_data['amount'],
                    category=expense_data['category'],
                    type='Expense',
                    description=expense_data['description'],
                    date=expense_date,
                    user_id=user.id
                )
                transactions.append(expense)
                db.session.add(expense)
    
    return transactions

def create_demo_user_with_comprehensive_data():
    """Create a demo user with comprehensive financial data"""
    demo_user = User.query.filter_by(username='demo_user').first()
    if not demo_user:
        demo_user = User(username='demo_user', email='demo@example.com')
        demo_user.set_password('demo123')
        db.session.add(demo_user)
        db.session.commit()  # Commit to get the user ID
    
    print(f"Creating comprehensive data for demo user: {demo_user.username}")
    
    # Clear existing transactions for demo user
    Transaction.query.filter_by(user_id=demo_user.id).delete()
    
    # Create a full year of data
    start_date = datetime.now() - timedelta(days=365)
    
    # Monthly salary
    for month in range(12):
        salary_date = start_date + timedelta(days=month * 30)
        salary = Transaction(
            amount=5500.00,
            category='Salary / Wages',
            type='Income',
            description=f'Monthly salary - {salary_date.strftime("%B %Y")}',
            date=salary_date,
            user_id=demo_user.id
        )
        db.session.add(salary)
    
    # Quarterly bonus
    for quarter in range(4):
        bonus_date = start_date + timedelta(days=quarter * 90 + 15)
        bonus = Transaction(
            amount=2000.00,
            category='Salary / Wages',
            type='Income',
            description=f'Q{quarter + 1} Performance Bonus',
            date=bonus_date,
            user_id=demo_user.id
        )
        db.session.add(bonus)
    
    # Regular expenses
    regular_expenses = [
        {'category': 'Rent / Mortgage', 'amount': 1200.00, 'description': 'Monthly rent'},
        {'category': 'Utilities', 'amount': 150.00, 'description': 'Electricity & Water'},
        {'category': 'Groceries', 'amount': 400.00, 'description': 'Monthly groceries'},
        {'category': 'Transportation', 'amount': 200.00, 'description': 'Gas & Public transport'},
        {'category': 'Subscriptions', 'amount': 50.00, 'description': 'Netflix, Spotify, etc.'},
        {'category': 'Healthcare', 'amount': 100.00, 'description': 'Health insurance'},
    ]
    
    for expense_data in regular_expenses:
        for month in range(12):
            expense_date = start_date + timedelta(days=month * 30 + random.randint(1, 5))
            expense = Transaction(
                amount=expense_data['amount'],
                category=expense_data['category'],
                type='Expense',
                description=expense_data['description'],
                date=expense_date,
                user_id=demo_user.id
            )
            db.session.add(expense)
    
    # Random expenses
    random_expenses = [
        {'category': 'Food & Dining', 'amount': 45.50, 'description': 'Dinner at restaurant'},
        {'category': 'Food & Dining', 'amount': 12.30, 'description': 'Coffee shop'},
        {'category': 'Shopping', 'amount': 89.99, 'description': 'New clothes'},
        {'category': 'Entertainment', 'amount': 25.00, 'description': 'Movie tickets'},
        {'category': 'Travel', 'amount': 350.00, 'description': 'Weekend trip'},
        {'category': 'Education', 'amount': 150.00, 'description': 'Online course'},
        {'category': 'Shopping', 'amount': 299.99, 'description': 'Electronics purchase'},
        {'category': 'Food & Dining', 'amount': 67.80, 'description': 'Grocery shopping'},
        {'category': 'Transportation', 'amount': 45.00, 'description': 'Uber rides'},
        {'category': 'Entertainment', 'amount': 15.00, 'description': 'Streaming service'},
    ]
    
    for _ in range(50):  # 50 random expenses throughout the year
        expense_data = random.choice(random_expenses)
        expense_date = start_date + timedelta(days=random.randint(0, 365))
        expense = Transaction(
            amount=expense_data['amount'],
            category=expense_data['category'],
            type='Expense',
            description=expense_data['description'],
            date=expense_date,
            user_id=demo_user.id
        )
        db.session.add(expense)
    
    return demo_user

def main():
    """Main function to seed the database"""
    print("Starting database seeding...")
    
    # Create Flask app
    app = create_app('development')
    
    with app.app_context():
        try:
            # Create sample users
            print("\nCreating sample users...")
            users = create_sample_users()
            db.session.commit()  # Commit users first to get their IDs
            
            # Create sample transactions
            print("\nCreating sample transactions...")
            transactions = create_sample_transactions(users)
            
            # Create comprehensive demo user data
            print("\nCreating comprehensive demo user data...")
            demo_user = create_demo_user_with_comprehensive_data()
            
            # Commit all changes
            db.session.commit()
            
            print(f"\nDatabase seeding completed successfully!")
            print(f"Created {len(users)} users")
            print(f"Created {len(transactions)} transactions")
            print(f"Demo user '{demo_user.username}' has comprehensive financial data")
            
            # Display summary
            print(f"\nSummary:")
            for user in users:
                user_transactions = Transaction.query.filter_by(user_id=user.id).count()
                total_income = db.session.query(db.func.sum(Transaction.amount)).filter(
                    Transaction.user_id == user.id, Transaction.type == 'Income'
                ).scalar() or 0
                total_expenses = db.session.query(db.func.sum(Transaction.amount)).filter(
                    Transaction.user_id == user.id, Transaction.type == 'Expense'
                ).scalar() or 0
                savings = total_income - total_expenses
                
                print(f"  - {user.username}: {user_transactions} transactions, "
                      f"Income: ${total_income:.2f}, Expenses: ${total_expenses:.2f}, "
                      f"Savings: ${savings:.2f}")
            
            print(f"\nLogin credentials:")
            print(f"  - admin / admin123 (default admin)")
            print(f"  - demo_user / demo123 (comprehensive data)")
            print(f"  - john_doe / password123")
            print(f"  - jane_smith / password123")
            print(f"  - mike_wilson / password123")
            print(f"  - sarah_jones / password123")
            
        except Exception as e:
            print(f"Error during database seeding: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    main()
