from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.compliance_service import ComplianceService
import logging

logger = logging.getLogger(__name__)

bp = Blueprint('compliance', __name__, url_prefix='/api/compliance')

@bp.route('/kyc-verify', methods=['POST'])
@jwt_required()
def kyc_verify():
    """Perform KYC verification"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        kyc_document_id = data.get('kyc_document_id')
        document_type = data.get('document_type', 'ID')
        
        if not kyc_document_id:
            return jsonify({'error': 'KYC document ID is required'}), 400
        
        result = ComplianceService.perform_kyc_check(user_id, kyc_document_id, document_type)
        
        if result['success']:
            return jsonify({
                'success': True,
                'kyc_verified': result['kyc_verified'],
                'message': 'KYC verification completed'
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"KYC verification error: {str(e)}")
        return jsonify({'error': 'KYC verification failed'}), 500

@bp.route('/aml-check', methods=['POST'])
@jwt_required()
def aml_check():
    """Perform AML check"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        amount = data.get('amount', 0)
        
        result = ComplianceService.perform_aml_check(
            user_id,
            {'amount': amount, 'recent_transactions': 0}
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'suspicious': result['suspicious'],
                'reason': result.get('reason'),
                'aml_risk_level': result['aml_risk_level']
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"AML check error: {str(e)}")
        return jsonify({'error': 'AML check failed'}), 500

@bp.route('/sanctions-check', methods=['POST'])
@jwt_required()
def sanctions_check():
    """Check against sanctions lists"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        user_name = data.get('user_name', '')
        
        result = ComplianceService.check_sanctions_list(user_id, user_name)
        
        if result['success']:
            return jsonify({
                'success': True,
                'sanctioned': result['sanctioned'],
                'message': 'Sanctions check completed'
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Sanctions check error: {str(e)}")
        return jsonify({'error': 'Sanctions check failed'}), 500

@bp.route('/compliance-report', methods=['GET'])
@jwt_required()
def compliance_report():
    """Generate compliance report"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date or not end_date:
            return jsonify({'error': 'start_date and end_date parameters required'}), 400
        
        result = ComplianceService.generate_compliance_report(start_date, end_date)
        
        if result['success']:
            return jsonify({
                'success': True,
                'report': result['report']
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Compliance report error: {str(e)}")
        return jsonify({'error': 'Failed to generate compliance report'}), 500
