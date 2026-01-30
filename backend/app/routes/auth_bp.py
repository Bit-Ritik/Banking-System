from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from app.services.auth_service import AuthenticationService, SessionManager
from app.config import Config
import logging

logger = logging.getLogger(__name__)

bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'username', 'password', 'full_name']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Validate password strength
        password_valid, password_message = AuthenticationService.verify_password_strength(data['password'])
        if not password_valid:
            return jsonify({'error': password_message}), 400
        
        # Register user
        result = AuthenticationService.register(
            email=data['email'],
            username=data['username'],
            password=data['password'],
            full_name=data['full_name'],
            phone=data.get('phone'),
            address=data.get('address')
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'User registered successfully',
                'user_id': result['user_id']
            }), 201
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Registration error: {str(e)}", exc_info=True)
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500

@bp.route('/login', methods=['POST'])
def login():
    """User login"""
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400
        
        # Authenticate user
        result = AuthenticationService.login(data['email'], data['password'])
        
        if result['success']:
            # Create session
            session_result = SessionManager.create_session(
                result['user_id'],
                request.remote_addr,
                request.headers.get('User-Agent', '')
            )
            
            # Generate tokens
            access_token = create_access_token(identity=result['user_id'])
            refresh_token = create_refresh_token(identity=result['user_id'])
            
            return jsonify({
                'success': True,
                'user_id': result['user_id'],
                'email': result['email'],
                'username': result['username'],
                'access_token': access_token,
                'refresh_token': refresh_token,
                'two_factor_enabled': result['two_factor_enabled']
            }), 200
        else:
            return jsonify({'error': result['error']}), 401
    
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'error': 'Authentication failed'}), 500

@bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    try:
        user_id = get_jwt_identity()
        access_token = create_access_token(identity=user_id)
        
        return jsonify({
            'success': True,
            'access_token': access_token
        }), 200
    
    except Exception as e:
        logger.error(f"Refresh error: {str(e)}")
        return jsonify({'error': 'Token refresh failed'}), 500

@bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """User logout"""
    try:
        user_id = get_jwt_identity()
        
        # End session
        result = SessionManager.logout(request.headers.get('X-Session-Id', ''))
        
        return jsonify({
            'success': True,
            'message': 'Logged out successfully'
        }), 200
    
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        return jsonify({'error': 'Logout failed'}), 500

@bp.route('/verify-password-strength', methods=['POST'])
def verify_password_strength():
    """Verify password strength"""
    try:
        data = request.get_json()
        
        if not data.get('password'):
            return jsonify({'error': 'Password required'}), 400
        
        is_valid, message = AuthenticationService.verify_password_strength(data['password'])
        
        return jsonify({
            'valid': is_valid,
            'message': message
        }), 200
    
    except Exception as e:
        logger.error(f"Password strength check error: {str(e)}")
        return jsonify({'error': 'Password strength check failed'}), 500

@bp.route('/enable-2fa', methods=['POST'])
@jwt_required()
def enable_two_factor():
    """Enable two-factor authentication"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        method = data.get('method', 'email')
        
        result = AuthenticationService.enable_two_factor(user_id, method)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': f'Two-factor authentication enabled via {method}'
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"2FA enable error: {str(e)}")
        return jsonify({'error': 'Failed to enable 2FA'}), 500
@bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get user profile"""
    try:
        user_id = get_jwt_identity()
        
        result = AuthenticationService.get_user_profile(user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'user': result['user']
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Get profile error: {str(e)}")
        return jsonify({'error': 'Failed to get profile'}), 500

@bp.route('/profile', methods=['PUT'])
@jwt_required()
def edit_profile():
    """Edit user profile"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate allowed fields
        allowed_fields = ['full_name', 'phone', 'address', 'city', 'state', 'zip_code']
        update_data = {k: v for k, v in data.items() if k in allowed_fields}
        
        if not update_data:
            return jsonify({'error': 'No valid fields to update'}), 400
        
        result = AuthenticationService.update_user_profile(user_id, update_data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Profile updated successfully',
                'user': result['user']
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Edit profile error: {str(e)}")
        return jsonify({'error': 'Failed to update profile'}), 500

@bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """Change user password"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        if not current_password or not new_password:
            return jsonify({'error': 'Current and new password are required'}), 400
        
        # Verify current password
        auth_result = AuthenticationService.verify_password(user_id, current_password)
        if not auth_result['success']:
            return jsonify({'error': 'Current password is incorrect'}), 401
        
        # Validate new password strength
        password_valid, password_message = AuthenticationService.verify_password_strength(new_password)
        if not password_valid:
            return jsonify({'error': password_message}), 400
        
        # Change password
        result = AuthenticationService.change_password(user_id, new_password)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Password changed successfully'
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Change password error: {str(e)}")
        return jsonify({'error': 'Failed to change password'}), 500