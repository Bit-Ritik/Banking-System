import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration"""
    
    # Flask settings
    FLASK_ENV = os.getenv('FLASK_ENV', 'production')
    DEBUG = os.getenv('DEBUG', 'False') == 'True'
    
    # AWS Configuration
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID', 'local-key')
    AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY', 'local-secret')
    AWS_ENDPOINT_URL = os.getenv('AWS_ENDPOINT_URL', None)
    
    # DynamoDB Tables
    DYNAMODB_USERS_TABLE = os.getenv('DYNAMODB_USERS_TABLE', 'banking_users')
    DYNAMODB_TRANSACTIONS_TABLE = os.getenv('DYNAMODB_TRANSACTIONS_TABLE', 'banking_transactions')
    DYNAMODB_COMPLIANCE_TABLE = os.getenv('DYNAMODB_COMPLIANCE_TABLE', 'banking_compliance')
    DYNAMODB_FRAUD_ALERTS_TABLE = os.getenv('DYNAMODB_FRAUD_ALERTS_TABLE', 'banking_fraud_alerts')
    DYNAMODB_SESSIONS_TABLE = os.getenv('DYNAMODB_SESSIONS_TABLE', 'banking_sessions')
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    JWT_ALGORITHM = 'HS256'
    
    # CORS Configuration
    CORS_ORIGINS = ['http://localhost:3000', 'http://localhost:5000']
    
    # Security Settings
    SESSION_TIMEOUT = 3600  # 1 hour in seconds
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION = 900  # 15 minutes
    
    # Encryption
    ENCRYPTION_ALGORITHM = 'AES-256'
    
    # Fraud Detection Settings
    FRAUD_DETECTION_ENABLED = True
    ANOMALY_THRESHOLD = 0.85
    VELOCITY_CHECK_WINDOW = 3600  # 1 hour
    MAX_TRANSACTIONS_PER_HOUR = 10
    LARGE_TRANSACTION_THRESHOLD = 10000  # Amount
    
    # Compliance Settings
    AML_ENABLED = True  # Anti-Money Laundering
    KYC_ENABLED = True  # Know Your Customer
    TRANSACTION_REPORTING_THRESHOLD = 10000
    SUSPICIOUS_ACTIVITY_THRESHOLD = 5000
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/banking_system.log')

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'
    CORS_ORIGINS = ['http://localhost:3000', 'http://localhost:5000', 'http://127.0.0.1:3000']

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'
    CORS_ORIGINS = [os.getenv('CORS_ORIGIN', 'https://yourdomain.com')]

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    DYNAMODB_USERS_TABLE = 'test_banking_users'
    DYNAMODB_TRANSACTIONS_TABLE = 'test_banking_transactions'
