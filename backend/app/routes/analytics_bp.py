from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.fraud_detection import FraudDetectionService
import logging

logger = logging.getLogger(__name__)

bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')

@bp.route('/fraud-detection', methods=['POST'])
@jwt_required()
def fraud_detection():
    """Analyze transaction for fraud"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        transaction_data = {
            'amount': data.get('amount'),
            'created_at': data.get('created_at'),
            'transaction_type': data.get('transaction_type'),
            'device_id': data.get('device_id'),
            'ip_address': data.get('ip_address'),
            'location': data.get('location', {})
        }
        
        result = FraudDetectionService.calculate_fraud_score(user_id, transaction_data)
        
        return jsonify({
            'success': True,
            'fraud_score': result['score'],
            'is_risky': result['is_risky'],
            'risk_factors': result['risk_factors'],
            'recommendation': result['recommendation']
        }), 200
    
    except Exception as e:
        logger.error(f"Fraud detection error: {str(e)}")
        return jsonify({'error': 'Fraud detection analysis failed'}), 500

@bp.route('/transaction-insights', methods=['GET'])
@jwt_required()
def transaction_insights():
    """Get transaction insights"""
    try:
        user_id = get_jwt_identity()
        from app.models.transaction import Transaction
        
        transactions = Transaction.get_user_transactions(user_id, limit=100)
        
        if not transactions:
            return jsonify({
                'success': True,
                'insights': {
                    'total_transactions': 0,
                    'total_amount': 0,
                    'average_amount': 0
                }
            }), 200
        
        # Calculate insights
        total_amount = sum(t.amount for t in transactions)
        completed = [t for t in transactions if t.status == 'completed']
        flagged = [t for t in transactions if t.is_flagged]
        
        insights = {
            'total_transactions': len(transactions),
            'completed_transactions': len(completed),
            'flagged_transactions': len(flagged),
            'total_amount': total_amount,
            'average_amount': total_amount / len(transactions) if transactions else 0,
            'highest_transaction': max((t.amount for t in transactions), default=0),
            'fraud_percentage': (len(flagged) / len(transactions) * 100) if transactions else 0
        }
        
        return jsonify({
            'success': True,
            'insights': insights
        }), 200
    
    except Exception as e:
        logger.error(f"Transaction insights error: {str(e)}")
        return jsonify({'error': 'Failed to generate insights'}), 500

@bp.route('/account-health', methods=['GET'])
@jwt_required()
def account_health():
    """Get account health metrics"""
    try:
        user_id = get_jwt_identity()
        from app.models.user import User
        
        user = User.get_by_id(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        health_metrics = {
            'kyc_verified': user.kyc_verified,
            'aml_risk_level': user.aml_risk_level,
            'two_factor_enabled': user.two_factor_enabled,
            'account_locked': user.account_locked,
            'last_login': user.last_login,
            'account_status': user.status
        }
        
        # Calculate health score (0-100)
        health_score = 100
        if not user.kyc_verified:
            health_score -= 20
        if user.aml_risk_level == 'high':
            health_score -= 25
        elif user.aml_risk_level == 'medium':
            health_score -= 15
        if not user.two_factor_enabled:
            health_score -= 10
        if user.account_locked:
            health_score -= 30
        
        return jsonify({
            'success': True,
            'health_score': health_score,
            'metrics': health_metrics
        }), 200
    
    except Exception as e:
        logger.error(f"Account health error: {str(e)}")
        return jsonify({'error': 'Failed to get account health'}), 500

@bp.route('/dashboard-summary', methods=['GET'])
@jwt_required()
def dashboard_summary():
    """Get dashboard summary data"""
    try:
        user_id = get_jwt_identity()
        from app.models.user import User
        from app.models.transaction import Transaction
        
        user = User.get_by_id(user_id)
        transactions = Transaction.get_user_transactions(user_id, limit=10)
        
        summary = {
            'user': {
                'email': user.email,
                'full_name': user.full_name,
                'kyc_verified': user.kyc_verified,
                'last_login': user.last_login
            },
            'transactions': {
                'recent_count': len(transactions),
                'total_amount': sum(t.amount for t in transactions),
                'average_amount': sum(t.amount for t in transactions) / len(transactions) if transactions else 0
            }
        }
        
        return jsonify({
            'success': True,
            'summary': summary
        }), 200
    
    except Exception as e:
        logger.error(f"Dashboard summary error: {str(e)}")
        return jsonify({'error': 'Failed to get dashboard summary'}), 500
