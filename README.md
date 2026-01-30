# Banking System

A comprehensive banking analytics platform with user authentication, transaction tracking, fraud detection, and compliance monitoring.

## Quick Start

### Prerequisites
- Python 3.8+
- Node.js 14+
- pip and npm

### Installation & Setup

1. **Create virtual environment** (optional but recommended):
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # On Windows
```

2. **Install Python dependencies**:
```bash
cd backend
pip install -r requirements.txt
```

3. **Install Node dependencies**:
```bash
cd frontend
npm install
```

4. **Start the system**:
```bash
python start.py
```

This will:
- Start backend on `http://localhost:5000`
- Start frontend on `http://localhost:3000`
- Open the app in your browser

## Manual Start (if needed)

**Terminal 1 - Backend**:
```bash
cd backend
python run.py
```

**Terminal 2 - Frontend**:
```bash
cd frontend
npm start
```

Then open `http://localhost:3000` in your browser.

## Project Structure

```
banking-system/
├── backend/                 # Flask API server
│   ├── app/
│   │   ├── routes/         # API endpoints
│   │   ├── services/       # Business logic
│   │   ├── models/         # Data models
│   │   └── utils/          # Utilities
│   ├── run.py              # Backend entry point
│   └── requirements.txt     # Python dependencies
├── frontend/               # React application
│   ├── src/
│   │   ├── pages/          # Pages
│   │   ├── components/     # React components
│   │   └── App.js
│   ├── package.json        # Node dependencies
│   └── public/
├── .env                    # Configuration
└── start.py                # Startup script
```

## Features

- **Authentication**: Secure user registration and login with JWT tokens
- **Transactions**: Track and manage financial transactions
- **Fraud Detection**: Real-time fraud detection and alerts
- **Compliance**: KYC/AML compliance tracking
- **Reports**: Transaction analytics and reporting
- **Security**: Password hashing, encryption, and secure sessions

## Configuration

Edit `.env` file to configure:
- Database settings
- JWT secret key
- CORS origins
- API endpoints

## Testing

Run registration form:
1. Go to `http://localhost:3000/register`
2. Create an account with password containing:
   - 8+ characters
   - Uppercase letter
   - Lowercase letter
   - Number
   - Special character (e.g., !@#$%^&*)
3. Log in with your credentials

## Database

The system uses SQLite (local mock) for development. Password validation and authentication are fully functional.

## Troubleshooting

**Backend won't start**:
- Check Python 3.8+ is installed: `python --version`
- Install dependencies: `pip install -r backend/requirements.txt`

**Frontend won't start**:
- Check Node.js is installed: `node --version`
- Install dependencies: `cd frontend && npm install`

**Port already in use**:
- Kill process on port 5000: `netstat -ano | findstr :5000`
- Kill process on port 3000: `netstat -ano | findstr :3000`
