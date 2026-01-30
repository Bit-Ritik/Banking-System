from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.report_service import ReportService
import logging

logger = logging.getLogger(__name__)

bp = Blueprint('reports', __name__, url_prefix='/api/reports')

@bp.route('/transaction-summary', methods=['GET'])
@jwt_required()
def transaction_summary():
    """Generate transaction summary report"""
    try:
        user_id = get_jwt_identity()
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        result = ReportService.generate_transaction_summary(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'report': result['report']
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Transaction summary report error: {str(e)}")
        return jsonify({'error': 'Failed to generate report'}), 500

@bp.route('/spending-analysis', methods=['GET'])
@jwt_required()
def spending_analysis():
    """Generate spending analysis report"""
    try:
        user_id = get_jwt_identity()
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        result = ReportService.generate_spending_analysis(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'report': result['report']
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Spending analysis report error: {str(e)}")
        return jsonify({'error': 'Failed to generate report'}), 500

@bp.route('/risk-assessment', methods=['GET'])
@jwt_required()
def risk_assessment():
    """Generate risk assessment report"""
    try:
        user_id = get_jwt_identity()
        period_days = request.args.get('period_days', 30, type=int)
        
        result = ReportService.generate_risk_assessment(
            user_id=user_id,
            period_days=period_days
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'report': result['report']
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Risk assessment report error: {str(e)}")
        return jsonify({'error': 'Failed to generate report'}), 500

@bp.route('/<report_id>/export', methods=['GET'])
@jwt_required()
def export_report(report_id):
    """Export report in specified format"""
    try:
        format_type = request.args.get('format', 'json')
        
        if format_type not in ['json', 'csv', 'pdf']:
            return jsonify({'error': 'Invalid format. Must be json, csv, or pdf'}), 400
        
        result = ReportService.export_report(report_id, format_type)
        
        if result['success']:
            return jsonify({
                'success': True,
                'format': format_type
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
    
    except Exception as e:
        logger.error(f"Export report error: {str(e)}")
        return jsonify({'error': 'Failed to export report'}), 500
