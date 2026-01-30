from datetime import datetime, timedelta
from app.config import Config
from app.utils.aws_dynamodb import DynamoDBManager
import logging
import uuid

logger = logging.getLogger(__name__)

class ComplianceService:
    """Regulatory compliance tracking service"""
    
    @staticmethod
    def perform_kyc_check(user_id, kyc_document_id, document_type='ID'):
        """Perform Know Your Customer (KYC) verification"""
        try:
            from app.models.user import User
            
            user = User.get_by_id(user_id)
            if not user:
                return {'success': False, 'error': 'User not found'}
            
            # In real system, integrate with document verification service
            # For now, simulate KYC verification
            user.kyc_verified = True
            user.kyc_doc_id = kyc_document_id
            
            if User.save(user):
                # Log compliance action
                ComplianceService._log_compliance_action(
                    user_id, 
                    'KYC_VERIFIED', 
                    {'document_id': kyc_document_id, 'document_type': document_type}
                )
                logger.info(f"KYC verification completed for user {user_id}")
                return {'success': True, 'kyc_verified': True}
            else:
                return {'success': False, 'error': 'Failed to update user'}
        
        except Exception as e:
            logger.error(f"Error performing KYC check: {str(e)}")
            return {'success': False, 'error': 'KYC verification failed'}
    
    @staticmethod
    def perform_aml_check(user_id, transaction_data):
        """Perform Anti-Money Laundering (AML) check"""
        try:
            from app.models.user import User
            
            user = User.get_by_id(user_id)
            if not user:
                return {'success': False, 'error': 'User not found'}
            
            transaction_amount = transaction_data.get('amount', 0)
            
            # Check if transaction exceeds reporting threshold
            suspicious = False
            reason = None
            
            if transaction_amount >= Config.TRANSACTION_REPORTING_THRESHOLD:
                suspicious = True
                reason = f"Large transaction amount: ${transaction_amount}"
                user.aml_risk_level = 'medium'
            
            # Check for structuring (multiple transactions below threshold)
            if transaction_amount >= Config.SUSPICIOUS_ACTIVITY_THRESHOLD:
                # Check recent transactions
                recent_transactions = transaction_data.get('recent_transactions', 0)
                if recent_transactions >= 3:
                    suspicious = True
                    reason = "Possible structuring detected"
                    user.aml_risk_level = 'high'
            
            if User.save(user):
                # Log compliance action
                ComplianceService._log_compliance_action(
                    user_id,
                    'AML_CHECK',
                    {'amount': transaction_amount, 'suspicious': suspicious, 'reason': reason}
                )
                
                logger.info(f"AML check completed for user {user_id}: {reason}")
                return {
                    'success': True,
                    'suspicious': suspicious,
                    'reason': reason,
                    'aml_risk_level': user.aml_risk_level
                }
            else:
                return {'success': False, 'error': 'Failed to update user'}
        
        except Exception as e:
            logger.error(f"Error performing AML check: {str(e)}")
            return {'success': False, 'error': 'AML check failed'}
    
    @staticmethod
    def check_sanctions_list(user_id, user_name):
        """Check user against sanctions lists"""
        try:
            # In real system, integrate with external sanctions list API
            # For now, simulate sanctions check
            is_sanctioned = False
            
            ComplianceService._log_compliance_action(
                user_id,
                'SANCTIONS_CHECK',
                {'user_name': user_name, 'sanctioned': is_sanctioned}
            )
            
            logger.info(f"Sanctions check completed for user {user_id}")
            return {'success': True, 'sanctioned': is_sanctioned}
        
        except Exception as e:
            logger.error(f"Error checking sanctions list: {str(e)}")
            return {'success': False, 'error': 'Sanctions check failed'}
    
    @staticmethod
    def generate_compliance_report(start_date, end_date, user_id=None):
        """Generate compliance report"""
        try:
            db = DynamoDBManager()
            
            # Query compliance logs
            response = db.scan(
                Config.DYNAMODB_COMPLIANCE_TABLE,
                filter_expression='created_at BETWEEN :start_date AND :end_date',
                expression_attribute_values={
                    ':start_date': start_date,
                    ':end_date': end_date
                }
            )
            
            compliance_logs = response.get('Items', [])
            
            # Generate report
            report = {
                'report_id': str(uuid.uuid4()),
                'generated_at': datetime.utcnow().isoformat(),
                'period': {'start': start_date, 'end': end_date},
                'total_checks': len(compliance_logs),
                'kyc_verifications': sum(1 for log in compliance_logs if log.get('action') == 'KYC_VERIFIED'),
                'aml_checks': sum(1 for log in compliance_logs if log.get('action') == 'AML_CHECK'),
                'sanctions_checks': sum(1 for log in compliance_logs if log.get('action') == 'SANCTIONS_CHECK'),
                'logs': compliance_logs
            }
            
            logger.info(f"Compliance report generated: {report['report_id']}")
            return {'success': True, 'report': report}
        
        except Exception as e:
            logger.error(f"Error generating compliance report: {str(e)}")
            return {'success': False, 'error': 'Failed to generate report'}
    
    @staticmethod
    def _log_compliance_action(user_id, action, details):
        """Log compliance action to DynamoDB"""
        try:
            db = DynamoDBManager()
            
            log_data = {
                'log_id': {'S': str(uuid.uuid4())},
                'user_id': {'S': user_id},
                'action': {'S': action},
                'details': {'S': str(details)},
                'created_at': {'S': datetime.utcnow().isoformat()},
            }
            
            db.put_item(Config.DYNAMODB_COMPLIANCE_TABLE, log_data)
        
        except Exception as e:
            logger.error(f"Error logging compliance action: {str(e)}")
