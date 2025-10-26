# Personal Finance Manager - Backend API

A Flask-based REST API for managing personal finances with user authentication and transaction tracking.

## Features

- **User Authentication**: JWT-based authentication with registration and login
- **Transaction Management**: CRUD operations for income and expense tracking
- **Database Migrations**: Flask-Migrate for database schema management
- **CORS Support**: Cross-origin resource sharing for React frontend
- **Password Security**: Secure password hashing with Werkzeug
- **Modular Structure**: Organized code with blueprints and separate modules

## Project Structure

```
backend/
├── app.py                 # Flask application entry point
├── config.py              # Configuration settings
├── models.py              # SQLAlchemy database models
├── utils.py               # Utility functions and decorators
├── requirements.txt       # Python dependencies
├── routes/
│   ├── __init__.py
│   ├── auth.py           # Authentication endpoints
│   └── transactions.py   # Transaction CRUD endpoints
└── migrations/           # Database migration files
```

## Dependencies

- **Flask**: Web framework
- **Flask-SQLAlchemy**: ORM for database operations
- **Flask-Migrate**: Database migrations
- **Flask-CORS**: Cross-origin resource sharing
- **Flask-JWT-Extended**: JWT authentication
- **Werkzeug**: Password hashing and utilities
- **SQLAlchemy**: Database toolkit

## Installation

1. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # or
   source venv/bin/activate  # Linux/Mac
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize database migrations**:
   ```bash
   flask db init
   flask db migrate -m "Initial migration"
   flask db upgrade
   ```

4. **Run the application**:
   ```bash
   python app.py
   ```

The API will be available at `http://localhost:5000`

## API Endpoints

### Authentication (`/api/auth`)

- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/profile` - Get user profile (requires JWT)
- `PUT /api/auth/profile` - Update user profile (requires JWT)
- `POST /api/auth/change-password` - Change password (requires JWT)

### Transactions (`/api/transactions`)

- `GET /api/transactions` - Get user's transactions (requires JWT)
- `POST /api/transactions` - Create new transaction (requires JWT)
- `GET /api/transactions/<id>` - Get specific transaction (requires JWT)
- `PUT /api/transactions/<id>` - Update transaction (requires JWT)
- `DELETE /api/transactions/<id>` - Delete transaction (requires JWT)
- `GET /api/transactions/summary` - Get financial summary (requires JWT)
- `GET /api/transactions/categories` - Get available categories

### Utility Endpoints

- `GET /api/health` - Health check
- `GET /api/categories` - Get transaction categories (legacy)

## Database Models

### User Model
- `id`: Primary key
- `username`: Unique username
- `email`: Unique email address
- `password_hash`: Hashed password
- `created_at`: Account creation timestamp
- `is_active`: Account status

### Transaction Model
- `id`: Primary key
- `amount`: Transaction amount
- `category`: Transaction category
- `type`: 'Income' or 'Expense'
- `description`: Optional description
- `date`: Transaction date
- `user_id`: Foreign key to User
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

## Configuration

The application uses environment-based configuration:

- **Development**: Uses `data_dev.db` SQLite database
- **Production**: Uses environment variable `DATABASE_URL`
- **Testing**: Uses `data_test.db` SQLite database

Set environment variables:
- `FLASK_ENV`: Environment (development/production/testing)
- `SECRET_KEY`: Flask secret key
- `JWT_SECRET_KEY`: JWT signing key
- `DATABASE_URL`: Database connection string

## Authentication

The API uses JWT (JSON Web Tokens) for authentication:

1. **Register/Login**: Returns a JWT token
2. **Protected Routes**: Include `Authorization: Bearer <token>` header
3. **Token Expiration**: Tokens expire after 24 hours

## Example Usage

### Register a new user:
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "john_doe", "email": "john@example.com", "password": "secure123"}'
```

### Login:
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "john_doe", "password": "secure123"}'
```

### Create a transaction:
```bash
curl -X POST http://localhost:5000/api/transactions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your-jwt-token>" \
  -d '{"amount": 100.50, "category": "Food & Dining", "type": "Expense", "description": "Lunch"}'
```

## Default Admin User

On first run, a default admin user is created:
- **Username**: `admin`
- **Email**: `admin@example.com`
- **Password**: `admin123`

**Important**: Change the default password in production!

## Development

### Running in Development Mode:
```bash
export FLASK_ENV=development
python app.py
```

### Database Migrations:
```bash
# Create a new migration
flask db migrate -m "Description of changes"

# Apply migrations
flask db upgrade

# Rollback migration
flask db downgrade
```

### Testing:
```bash
export FLASK_ENV=testing
python -m pytest  # If you add tests
```

## Security Notes

- Change default secret keys in production
- Use environment variables for sensitive configuration
- Implement rate limiting for production
- Use HTTPS in production
- Regularly update dependencies
- Validate all input data
- Use strong password requirements