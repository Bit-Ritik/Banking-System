from datetime import datetime, timedelta
from app.models.user import User
from app.utils.encryption import encrypt_data, decrypt_data
from app.config import Config
import logging
import uuid

logger = logging.getLogger(__name__)

class AuthenticationService:
    """User authentication service"""
    
    @staticmethod
    def register(email, username, password, full_name, phone=None, address=None):
        """Register a new user"""
        try:
            # Check if user already exists
            existing_user = User.get_by_email(email)
            if existing_user:
                return {'success': False, 'error': 'Email already registered'}
            
            # Create new user
            user = User(
                email=email,
                username=username,
                full_name=full_name,
                phone=phone,
                address=address,
                status='active',
                kyc_verified=False,
                aml_risk_level='low'
            )
            
            # Set password
            user.set_password(password)
            
            # Save to database
            if User.save(user):
                logger.info(f"User registered: {user.user_id}")
                return {
                    'success': True,
                    'user_id': user.user_id,
                    'email': user.email
                }
            else:
                return {'success': False, 'error': 'Failed to register user'}
        
        except Exception as e:
            logger.error(f"Registration error: {str(e)}")
            return {'success': False, 'error': 'Registration failed'}
    
    @staticmethod
    def login(email, password):
        """Authenticate user login"""
        try:
            user = User.get_by_email(email)
            
            if not user:
                return {'success': False, 'error': 'Invalid credentials', 'user_id': None}
            
            # Check if account is locked
            if user.account_locked:
                if user.lockout_until:
                    lockout_time = datetime.fromisoformat(user.lockout_until)
                    if datetime.utcnow() < lockout_time:
                        minutes_remaining = int((lockout_time - datetime.utcnow()).total_seconds() / 60)
                        return {
                            'success': False,
                            'error': f'Account locked. Try again in {minutes_remaining} minutes',
                            'user_id': None
                        }
                    else:
                        # Unlock account
                        user.account_locked = False
                        user.lockout_until = None
                        user.failed_login_attempts = 0
                        User.save(user)
            
            # Verify password
            if not user.verify_password(password):
                # Increment failed login attempts
                user.failed_login_attempts += 1
                
                if user.failed_login_attempts >= Config.MAX_LOGIN_ATTEMPTS:
                    user.account_locked = True
                    user.lockout_until = (datetime.utcnow() + timedelta(seconds=Config.LOCKOUT_DURATION)).isoformat()
                    logger.warning(f"Account locked for user {user.user_id} due to failed login attempts")
                
                User.save(user)
                return {'success': False, 'error': 'Invalid credentials', 'user_id': None}
            
            # Reset failed login attempts and update last login
            user.failed_login_attempts = 0
            user.account_locked = False
            user.last_login = datetime.utcnow().isoformat()
            User.save(user)
            
            logger.info(f"User logged in: {user.user_id}")
            return {
                'success': True,
                'user_id': user.user_id,
                'email': user.email,
                'username': user.username,
                'two_factor_enabled': user.two_factor_enabled
            }
        
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            return {'success': False, 'error': 'Authentication failed', 'user_id': None}
    
    @staticmethod
    def verify_password_strength(password):
        """Verify password strength"""
        if len(password) < 8:
            return False, "Password must be at least 8 characters"
        
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in '!@#$%^&*()-_=+[]{}|;:,.<>?' for c in password)
        
        if not (has_upper and has_lower and has_digit and has_special):
            return False, "Password must contain uppercase, lowercase, digit, and special character"
        
        return True, "Password is strong"
    
    @staticmethod
    def enable_two_factor(user_id, method='email'):
        """Enable two-factor authentication"""
        try:
            user = User.get_by_id(user_id)
            if not user:
                return {'success': False, 'error': 'User not found'}
            
            user.two_factor_enabled = True
            user.two_factor_method = method
            
            if User.save(user):
                logger.info(f"Two-factor authentication enabled for user {user_id}")
                return {'success': True}
            else:
                return {'success': False, 'error': 'Failed to enable 2FA'}
        
        except Exception as e:
            logger.error(f"Error enabling 2FA: {str(e)}")
            return {'success': False, 'error': 'Failed to enable 2FA'}
    
    @staticmethod
    def get_user_profile(user_id):
        """Get user profile"""
        try:
            user = User.get_by_id(user_id)
            if not user:
                return {'success': False, 'error': 'User not found'}
            
            return {
                'success': True,
                'user': {
                    'user_id': user.user_id,
                    'email': user.email,
                    'username': user.username,
                    'full_name': user.full_name,
                    'phone': user.phone,
                    'address': user.address,
                    'kyc_verified': user.kyc_verified,
                    'aml_risk_level': user.aml_risk_level,
                    'status': user.status,
                    'two_factor_enabled': user.two_factor_enabled
                }
            }
        except Exception as e:
            logger.error(f"Error getting profile: {str(e)}")
            return {'success': False, 'error': 'Failed to get profile'}
    
    @staticmethod
    def update_user_profile(user_id, update_data):
        """Update user profile"""
        try:
            user = User.get_by_id(user_id)
            if not user:
                return {'success': False, 'error': 'User not found'}
            
            # Update allowed fields
            for key, value in update_data.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            
            if User.save(user):
                logger.info(f"Profile updated for user {user_id}")
                return {
                    'success': True,
                    'user': {
                        'user_id': user.user_id,
                        'email': user.email,
                        'username': user.username,
                        'full_name': user.full_name,
                        'phone': user.phone,
                        'address': user.address,
                        'kyc_verified': user.kyc_verified,
                        'aml_risk_level': user.aml_risk_level,
                        'status': user.status
                    }
                }
            else:
                return {'success': False, 'error': 'Failed to update profile'}
        except Exception as e:
            logger.error(f"Error updating profile: {str(e)}")
            return {'success': False, 'error': 'Failed to update profile'}
    
    @staticmethod
    def verify_password(user_id, password):
        """Verify user password"""
        try:
            user = User.get_by_id(user_id)
            if not user:
                return {'success': False, 'error': 'User not found'}
            
            if user.verify_password(password):
                return {'success': True}
            else:
                return {'success': False, 'error': 'Invalid password'}
        except Exception as e:
            logger.error(f"Error verifying password: {str(e)}")
            return {'success': False, 'error': 'Failed to verify password'}
    
    @staticmethod
    def change_password(user_id, new_password):
        """Change user password"""
        try:
            user = User.get_by_id(user_id)
            if not user:
                return {'success': False, 'error': 'User not found'}
            
            user.set_password(new_password)
            
            if User.save(user):
                logger.info(f"Password changed for user {user_id}")
                return {'success': True}
            else:
                return {'success': False, 'error': 'Failed to change password'}
        except Exception as e:
            logger.error(f"Error changing password: {str(e)}")
            return {'success': False, 'error': 'Failed to change password'}

class SessionManager:
    """Session management service"""
    
    @staticmethod
    def create_session(user_id, ip_address, user_agent):
        """Create user session"""
        from app.utils.aws_dynamodb import DynamoDBManager
        
        try:
            db = DynamoDBManager()
            session_id = str(uuid.uuid4())
            
            session_data = {
                'session_id': {'S': session_id},
                'user_id': {'S': user_id},
                'ip_address': {'S': ip_address},
                'user_agent': {'S': user_agent},
                'created_at': {'S': datetime.utcnow().isoformat()},
                'expires_at': {'S': (datetime.utcnow() + timedelta(seconds=Config.SESSION_TIMEOUT)).isoformat()},
                'active': {'BOOL': True},
            }
            
            db.put_item(Config.DYNAMODB_SESSIONS_TABLE, session_data)
            logger.info(f"Session created for user {user_id}")
            
            return {
                'success': True,
                'session_id': session_id,
                'expires_at': session_data['expires_at']['S']
            }
        except Exception as e:
            logger.error(f"Error creating session: {str(e)}")
            return {'success': False, 'error': 'Failed to create session'}
    
    @staticmethod
    def validate_session(session_id, user_id):
        """Validate user session"""
        from app.utils.aws_dynamodb import DynamoDBManager
        
        try:
            db = DynamoDBManager()
            response = db.get_item(Config.DYNAMODB_SESSIONS_TABLE, 
                                  {'session_id': {'S': session_id}})
            
            if not response.get('Item'):
                return False
            
            session = response['Item']
            
            # Check user ID match
            if session.get('user_id', {}).get('S') != user_id:
                return False
            
            # Check if session is active
            if not session.get('active', {}).get('BOOL', False):
                return False
            
            # Check expiration
            expires_at = datetime.fromisoformat(session.get('expires_at', {}).get('S', ''))
            if datetime.utcnow() > expires_at:
                return False
            
            return True
        except Exception as e:
            logger.error(f"Error validating session: {str(e)}")
            return False
    
    @staticmethod
    def logout(session_id):
        """End user session"""
        from app.utils.aws_dynamodb import DynamoDBManager
        
        try:
            db = DynamoDBManager()
            db.update_item(
                Config.DYNAMODB_SESSIONS_TABLE,
                {'session_id': {'S': session_id}},
                'SET active = :active',
                expression_attribute_values={':active': {'BOOL': False}}
            )
            logger.info(f"Session {session_id} terminated")
            return {'success': True}
        except Exception as e:
            logger.error(f"Error logging out: {str(e)}")
            return {'success': False, 'error': 'Logout failed'}
