from datetime import datetime
import uuid
from enum import Enum
import logging
import hashlib
import secrets
from app.config import Config
from app.utils.encryption import EncryptionManager

logger = logging.getLogger(__name__)

class UserStatus(Enum):
    """User account statuses"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    DELETED = "deleted"

class User:
    """User model for banking system"""
    
    def __init__(self, user_id=None, email=None, username=None, full_name=None,
                 phone=None, address=None, status='active', kyc_verified=False,
                 aml_risk_level='low', created_at=None):
        self.user_id = user_id or str(uuid.uuid4())
        self.email = email
        self.username = username
        self.full_name = full_name
        self.phone = phone
        self.address = address
        self.status = status
        self.kyc_verified = kyc_verified
        self.aml_risk_level = aml_risk_level
        self.password_hash = None
        self.password_salt = None
        self.created_at = created_at or datetime.utcnow().isoformat()
        self.updated_at = datetime.utcnow().isoformat()
        self.last_login = None
        self.two_factor_enabled = False
        self.two_factor_method = None
        self.two_factor_secret = None
        self.account_locked = False
        self.failed_login_attempts = 0
        self.lockout_until = None
        self.profile_image_url = None
        self.preferences = {}
        self.validation_errors = []
    
    def set_password(self, password):
        """Hash and set password"""
        try:
            # Generate salt
            salt = secrets.token_hex(32)
            # Hash password with salt
            password_hash = hashlib.pbkdf2_hmac(
                'sha256',
                password.encode('utf-8'),
                salt.encode('utf-8'),
                100000
            )
            self.password_salt = salt
            self.password_hash = password_hash.hex()
            logger.info(f"Password set for user {self.user_id}")
        except Exception as e:
            logger.error(f"Failed to set password: {str(e)}")
            raise
    
    def verify_password(self, password):
        """Verify password against hash"""
        try:
            if not self.password_hash or not self.password_salt:
                return False
            
            password_hash = hashlib.pbkdf2_hmac(
                'sha256',
                password.encode('utf-8'),
                self.password_salt.encode('utf-8'),
                100000
            )
            return password_hash.hex() == self.password_hash
        except Exception as e:
            logger.error(f"Password verification failed: {str(e)}")
            return False
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'user_id': self.user_id,
            'email': self.email,
            'username': self.username,
            'full_name': self.full_name,
            'phone': self.phone,
            'address': self.address,
            'status': self.status,
            'kyc_verified': self.kyc_verified,
            'aml_risk_level': self.aml_risk_level,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'last_login': self.last_login,
            'two_factor_enabled': self.two_factor_enabled,
            'two_factor_method': self.two_factor_method,
            'account_locked': self.account_locked,
            'profile_image_url': self.profile_image_url,
            'preferences': self.preferences,
        }
    
    def from_dict(self, data):
        """Load user from dictionary"""
        for key, value in data.items():
            # Handle DynamoDB format (e.g., {'S': 'value'})
            actual_value = value
            if isinstance(value, dict):
                if 'S' in value:
                    actual_value = value['S']
                elif 'N' in value:
                    actual_value = float(value['N']) if '.' in value['N'] else int(value['N'])
                elif 'BOOL' in value:
                    actual_value = value['BOOL']
            
            if hasattr(self, key):
                setattr(self, key, actual_value)
    
    def validate(self):
        """Validate user data"""
        self.validation_errors = []
        
        if not self.email:
            self.validation_errors.append("Email is required")
        
        if not self.username:
            self.validation_errors.append("Username is required")
        
        if not self.full_name:
            self.validation_errors.append("Full name is required")
        
        if not self.password_hash:
            self.validation_errors.append("Password is required")
        
        return len(self.validation_errors) == 0
    
    @staticmethod
    def save(user, table_name=None):
        """Save user to DynamoDB"""
        from app.utils.aws_dynamodb import DynamoDBManager
        
        if table_name is None:
            table_name = Config.DYNAMODB_USERS_TABLE
        
        try:
            user.updated_at = datetime.utcnow().isoformat()
            
            # Validate user before saving
            if not user.validate():
                logger.error(f"User validation failed: {user.validation_errors}")
                return False
            
            db = DynamoDBManager()
            user_data = {
                'user_id': {'S': user.user_id},
                'email': {'S': user.email},
                'username': {'S': user.username},
                'full_name': {'S': user.full_name},
                'phone': {'S': user.phone or ''},
                'address': {'S': user.address or ''},
                'password_hash': {'S': user.password_hash},
                'password_salt': {'S': user.password_salt},
                'status': {'S': user.status},
                'kyc_verified': {'BOOL': user.kyc_verified},
                'aml_risk_level': {'S': user.aml_risk_level},
                'created_at': {'S': user.created_at},
                'updated_at': {'S': user.updated_at},
                'last_login': {'S': user.last_login or ''},
                'two_factor_enabled': {'BOOL': user.two_factor_enabled},
                'two_factor_method': {'S': user.two_factor_method or ''},
                'two_factor_secret': {'S': user.two_factor_secret or ''},
                'account_locked': {'BOOL': user.account_locked},
                'failed_login_attempts': {'N': str(user.failed_login_attempts)},
                'lockout_until': {'S': user.lockout_until or ''},
                'profile_image_url': {'S': user.profile_image_url or ''},
            }
            
            db.put_item(table_name, user_data)
            logger.info(f"User {user.user_id} saved successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to save user: {str(e)}")
            return False
    
    @staticmethod
    def get_by_id(user_id, table_name=None):
        """Get user by ID"""
        from app.utils.aws_dynamodb import DynamoDBManager
        
        if table_name is None:
            table_name = Config.DYNAMODB_USERS_TABLE
        
        try:
            db = DynamoDBManager()
            response = db.get_item(table_name, {'user_id': {'S': user_id}})
            
            if response.get('Item'):
                user = User()
                user.from_dict(response['Item'])
                return user
            return None
        except Exception as e:
            logger.error(f"Failed to get user: {str(e)}")
            return None
    
    @staticmethod
    def get_by_email(email, table_name=None):
        """Get user by email"""
        from app.utils.aws_dynamodb import DynamoDBManager
        
        if table_name is None:
            table_name = Config.DYNAMODB_USERS_TABLE
        
        try:
            db = DynamoDBManager()
            response = db.scan(table_name, 
                             filter_expression='email = :email',
                             expression_attribute_values={':email': email})
            
            if response.get('Items') and len(response['Items']) > 0:
                user = User()
                user.from_dict(response['Items'][0])
                return user
            return None
        except Exception as e:
            logger.error(f"Failed to get user by email: {str(e)}")
            return None
    
    @staticmethod
    def get_by_username(username, table_name=None):
        """Get user by username"""
        from app.utils.aws_dynamodb import DynamoDBManager
        
        if table_name is None:
            table_name = Config.DYNAMODB_USERS_TABLE
        
        try:
            db = DynamoDBManager()
            response = db.scan(table_name,
                             filter_expression='username = :username',
                             expression_attribute_values={':username': username})
            
            if response.get('Items') and len(response['Items']) > 0:
                user = User()
                user.from_dict(response['Items'][0])
                return user
            return None
        except Exception as e:
            logger.error(f"Failed to get user by username: {str(e)}")
            return None
