from datetime import datetime, timedelta
from app.config import Config
from app.utils.aws_dynamodb import DynamoDBManager
import logging
import uuid
import json

logger = logging.getLogger(__name__)

class ReportService:
    """Financial report generation service"""
    
    @staticmethod
    def generate_transaction_summary(user_id, start_date=None, end_date=None):
        """Generate transaction summary report"""
        try:
            if start_date is None:
                start_date = (datetime.utcnow() - timedelta(days=30)).isoformat()
            if end_date is None:
                end_date = datetime.utcnow().isoformat()
            
            from app.models.transaction import Transaction
            
            transactions = Transaction.get_user_transactions(user_id, limit=500)
            
            # Filter by date range
            filtered_transactions = [
                t for t in transactions
                if start_date <= t.created_at <= end_date
            ]
            
            # Calculate statistics
            total_transactions = len(filtered_transactions)
            total_amount = sum(t.amount for t in filtered_transactions)
            
            by_type = {}
            by_status = {}
            
            for t in filtered_transactions:
                by_type[t.transaction_type] = by_type.get(t.transaction_type, 0) + 1
                by_status[t.status] = by_status.get(t.status, 0) + 1
            
            report = {
                'report_id': str(uuid.uuid4()),
                'report_type': 'TRANSACTION_SUMMARY',
                'user_id': user_id,
                'generated_at': datetime.utcnow().isoformat(),
                'period': {
                    'start': start_date,
                    'end': end_date
                },
                'summary': {
                    'total_transactions': total_transactions,
                    'total_amount': total_amount,
                    'average_amount': total_amount / total_transactions if total_transactions > 0 else 0,
                    'by_type': by_type,
                    'by_status': by_status
                },
                'transactions': [t.to_dict() for t in filtered_transactions]
            }
            
            logger.info(f"Transaction summary report generated: {report['report_id']}")
            return {'success': True, 'report': report}
        
        except Exception as e:
            logger.error(f"Error generating transaction summary: {str(e)}")
            return {'success': False, 'error': 'Failed to generate report'}
    
    @staticmethod
    def generate_spending_analysis(user_id, start_date=None, end_date=None):
        """Generate spending analysis report"""
        try:
            if start_date is None:
                start_date = (datetime.utcnow() - timedelta(days=90)).isoformat()
            if end_date is None:
                end_date = datetime.utcnow().isoformat()
            
            from app.models.transaction import Transaction
            
            transactions = Transaction.get_user_transactions(user_id, limit=500)
            
            # Filter by date range and status
            filtered_transactions = [
                t for t in transactions
                if start_date <= t.created_at <= end_date and t.status == 'completed'
            ]
            
            # Categorize spending
            spending_categories = {}
            
            for t in filtered_transactions:
                category = t.transaction_type
                if category not in spending_categories:
                    spending_categories[category] = {
                        'count': 0,
                        'total': 0,
                        'average': 0
                    }
                spending_categories[category]['count'] += 1
                spending_categories[category]['total'] += t.amount
            
            # Calculate averages
            for category in spending_categories:
                count = spending_categories[category]['count']
                spending_categories[category]['average'] = (
                    spending_categories[category]['total'] / count if count > 0 else 0
                )
            
            # Identify trends
            total_spent = sum(cat['total'] for cat in spending_categories.values())
            
            report = {
                'report_id': str(uuid.uuid4()),
                'report_type': 'SPENDING_ANALYSIS',
                'user_id': user_id,
                'generated_at': datetime.utcnow().isoformat(),
                'period': {
                    'start': start_date,
                    'end': end_date
                },
                'total_spent': total_spent,
                'spending_by_category': spending_categories,
                'insights': ReportService._generate_insights(spending_categories)
            }
            
            logger.info(f"Spending analysis report generated: {report['report_id']}")
            return {'success': True, 'report': report}
        
        except Exception as e:
            logger.error(f"Error generating spending analysis: {str(e)}")
            return {'success': False, 'error': 'Failed to generate report'}
    
    @staticmethod
    def generate_risk_assessment(user_id, period_days=30):
        """Generate risk assessment report"""
        try:
            db = DynamoDBManager()
            
            start_date = (datetime.utcnow() - timedelta(days=period_days)).isoformat()
            
            # Get fraud alerts
            response = db.scan(
                Config.DYNAMODB_FRAUD_ALERTS_TABLE,
                filter_expression='user_id = :user_id AND created_at > :start_date',
                expression_attribute_values={
                    ':user_id': user_id,
                    ':start_date': start_date
                }
            )
            
            fraud_alerts = response.get('Items', [])
            
            # Calculate risk metrics
            total_alerts = len(fraud_alerts)
            active_alerts = sum(1 for alert in fraud_alerts if alert.get('status', {}).get('S') == 'active')
            
            risk_level = 'LOW'
            if total_alerts > 10:
                risk_level = 'HIGH'
            elif total_alerts > 5:
                risk_level = 'MEDIUM'
            
            report = {
                'report_id': str(uuid.uuid4()),
                'report_type': 'RISK_ASSESSMENT',
                'user_id': user_id,
                'generated_at': datetime.utcnow().isoformat(),
                'period_days': period_days,
                'risk_level': risk_level,
                'fraud_alerts': {
                    'total': total_alerts,
                    'active': active_alerts,
                    'resolved': total_alerts - active_alerts
                },
                'recommendations': ReportService._get_risk_recommendations(risk_level, total_alerts)
            }
            
            logger.info(f"Risk assessment report generated: {report['report_id']}")
            return {'success': True, 'report': report}
        
        except Exception as e:
            logger.error(f"Error generating risk assessment: {str(e)}")
            return {'success': False, 'error': 'Failed to generate report'}
    
    @staticmethod
    def _generate_insights(spending_categories):
        """Generate insights from spending data"""
        insights = []
        
        if not spending_categories:
            return insights
        
        # Find top category
        top_category = max(spending_categories.items(), key=lambda x: x[1]['total'])
        insights.append(f"Top spending category: {top_category[0]} with ${top_category[1]['total']:.2f}")
        
        # Identify high-value categories
        total_spent = sum(cat['total'] for cat in spending_categories.values())
        for category, data in spending_categories.items():
            percentage = (data['total'] / total_spent * 100) if total_spent > 0 else 0
            if percentage > 30:
                insights.append(f"{category} accounts for {percentage:.1f}% of spending")
        
        return insights
    
    @staticmethod
    def _get_risk_recommendations(risk_level, alert_count):
        """Get recommendations based on risk level"""
        recommendations = []
        
        if risk_level == 'HIGH':
            recommendations.append("Enable two-factor authentication immediately")
            recommendations.append("Review all recent transactions carefully")
            recommendations.append("Consider changing your password")
        elif risk_level == 'MEDIUM':
            recommendations.append("Review recent fraud alerts")
            recommendations.append("Update security settings")
        else:
            recommendations.append("Continue monitoring your account")
            recommendations.append("Keep your password secure")
        
        return recommendations
    
    @staticmethod
    def export_report(report_id, format='json'):
        """Export report in specified format"""
        try:
            # In production, retrieve report from storage and format accordingly
            if format == 'pdf':
                # Would use a PDF generation library like reportlab
                pass
            elif format == 'csv':
                # Would convert to CSV format
                pass
            
            logger.info(f"Report exported: {report_id} as {format}")
            return {'success': True, 'format': format}
        
        except Exception as e:
            logger.error(f"Error exporting report: {str(e)}")
            return {'success': False, 'error': 'Failed to export report'}
