from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.transaction_service import TransactionService
from app.models.transaction import TransactionType
import logging

logger = logging.getLogger(__name__)

bp = Blueprint('transactions', __name__, url_prefix='/api/transactions')

@bp.route('/create', methods=['POST'])
@jwt_required()
def create_transaction():
    """Create a new transaction"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['amount', 'transaction_type']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Validate transaction type
        valid_types = [t.value for t in TransactionType]
        if data['transaction_type'] not in valid_types:
            return jsonify({'error': f'Invalid transaction type. Must be one of: {valid_types}'}), 400
        
        # Create transaction
        result = TransactionService.create_transaction(
            user_id=user_id,
            amount=data['amount'],
            transaction_type=data['transaction_type'],
            description=data.get('description'),
            recipient_id=data.get('recipient_id'),
            source_account=data.get('source_account'),
            destination_account=data.get('destination_account')
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'transaction_id': result['transaction_id'],
                'status': result['status'],
                'fraud_score': result['fraud_score']
            }), 201
        else:
            return jsonify({'error': result.get('error', 'Failed to create transaction')}), 400
    
    except Exception as e:
        logger.error(f"Transaction creation error: {str(e)}")
        return jsonify({'error': 'Failed to create transaction'}), 500

@bp.route('/<transaction_id>', methods=['GET'])
@jwt_required()
def get_transaction(transaction_id):
    """Get transaction details"""
    try:
        user_id = get_jwt_identity()
        
        result = TransactionService.get_transaction(transaction_id)
        
        if result['success']:
            transaction = result['transaction']
            # Verify ownership
            if transaction['user_id'] != user_id:
                return jsonify({'error': 'Unauthorized'}), 403
            
            return jsonify({
                'success': True,
                'transaction': transaction
            }), 200
        else:
            return jsonify({'error': result['error']}), 404
    
    except Exception as e:
        logger.error(f"Get transaction error: {str(e)}")
        return jsonify({'error': 'Failed to retrieve transaction'}), 500

@bp.route('/list', methods=['GET'])
@jwt_required()
def list_transactions():
    """List user's transactions"""
    try:
        user_id = get_jwt_identity()
        limit = request.args.get('limit', 50, type=int)
        
        result = TransactionService.get_user_transactions(user_id, limit)
        
        if result['success']:
            return jsonify({
                'success': True,
                'count': result['count'],
                'transactions': result['transactions']
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"List transactions error: {str(e)}")
        return jsonify({'error': 'Failed to list transactions'}), 500

@bp.route('/<transaction_id>/complete', methods=['POST'])
@jwt_required()
def complete_transaction(transaction_id):
    """Complete a transaction"""
    try:
        user_id = get_jwt_identity()
        
        # Verify ownership (in production, verify from transaction data)
        result = TransactionService.complete_transaction(transaction_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Transaction completed'
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Complete transaction error: {str(e)}")
        return jsonify({'error': 'Failed to complete transaction'}), 500

@bp.route('/<transaction_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_transaction(transaction_id):
    """Cancel a transaction"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json() or {}
        
        reason = data.get('reason')
        
        result = TransactionService.cancel_transaction(transaction_id, reason)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Transaction cancelled'
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Cancel transaction error: {str(e)}")
        return jsonify({'error': 'Failed to cancel transaction'}), 500
