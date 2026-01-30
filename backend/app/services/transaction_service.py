from datetime import datetime
from app.models.transaction import Transaction, TransactionStatus
from app.services.fraud_detection import FraudDetectionService
from app.services.compliance_service import ComplianceService
from app.config import Config
import logging

logger = logging.getLogger(__name__)

class TransactionService:
    """Transaction management service"""
    
    @staticmethod
    def create_transaction(user_id, amount, transaction_type, description=None, 
                          recipient_id=None, source_account=None, destination_account=None):
        """Create and validate new transaction"""
        try:
            # Create transaction object
            transaction = Transaction(
                user_id=user_id,
                amount=amount,
                transaction_type=transaction_type,
                description=description,
                recipient_id=recipient_id,
                source_account=source_account,
                destination_account=destination_account,
                status=TransactionStatus.PENDING.value
            )
            
            # Validate transaction
            if not transaction.validate():
                return {
                    'success': False,
                    'error': 'Validation failed',
                    'errors': transaction.validation_errors
                }
            
            # Perform fraud detection
            fraud_check = FraudDetectionService.calculate_fraud_score(user_id, {
                'amount': amount,
                'created_at': transaction.created_at,
                'transaction_type': transaction_type
            })
            
            transaction.fraud_score = fraud_check['score']
            
            if fraud_check['is_risky']:
                transaction.status = TransactionStatus.REVIEW_REQUIRED.value
                transaction.is_flagged = True
                transaction.flag_reason = f"Fraud score: {fraud_check['score']:.2f}"
                
                # Create fraud alert
                FraudDetectionService.create_fraud_alert(
                    user_id,
                    transaction.transaction_id,
                    fraud_check['score'],
                    fraud_check['recommendation']
                )
            else:
                transaction.status = TransactionStatus.PROCESSING.value
            
            # Perform AML check
            aml_result = ComplianceService.perform_aml_check(user_id, {
                'amount': amount,
                'recent_transactions': 0  # Would be calculated from DB in production
            })
            
            if aml_result.get('suspicious'):
                transaction.status = TransactionStatus.REVIEW_REQUIRED.value
                transaction.is_flagged = True
                transaction.flag_reason = aml_result.get('reason')
            
            # Save transaction
            if Transaction.save(transaction):
                logger.info(f"Transaction created: {transaction.transaction_id}")
                return {
                    'success': True,
                    'transaction_id': transaction.transaction_id,
                    'status': transaction.status,
                    'fraud_score': transaction.fraud_score
                }
            else:
                return {'success': False, 'error': 'Failed to save transaction'}
        
        except Exception as e:
            logger.error(f"Error creating transaction: {str(e)}")
            return {'success': False, 'error': 'Transaction creation failed'}
    
    @staticmethod
    def get_transaction(transaction_id):
        """Get transaction details"""
        try:
            transaction = Transaction.get_by_id(transaction_id)
            if transaction:
                return {
                    'success': True,
                    'transaction': transaction.to_dict()
                }
            else:
                return {'success': False, 'error': 'Transaction not found'}
        
        except Exception as e:
            logger.error(f"Error getting transaction: {str(e)}")
            return {'success': False, 'error': 'Failed to retrieve transaction'}
    
    @staticmethod
    def get_user_transactions(user_id, limit=50):
        """Get all transactions for a user"""
        try:
            transactions = Transaction.get_user_transactions(user_id, limit)
            
            return {
                'success': True,
                'count': len(transactions),
                'transactions': [t.to_dict() for t in transactions]
            }
        
        except Exception as e:
            logger.error(f"Error getting user transactions: {str(e)}")
            return {'success': False, 'error': 'Failed to retrieve transactions'}
    
    @staticmethod
    def complete_transaction(transaction_id):
        """Mark transaction as completed"""
        try:
            from app.utils.aws_dynamodb import DynamoDBManager
            
            db = DynamoDBManager()
            db.update_item(
                Config.DYNAMODB_TRANSACTIONS_TABLE,
                {'transaction_id': {'S': transaction_id}},
                'SET #status = :status, completed_at = :completed_at',
                expression_attribute_values={
                    ':status': {'S': TransactionStatus.COMPLETED.value},
                    ':completed_at': {'S': datetime.utcnow().isoformat()}
                },
                expression_attribute_names={'#status': 'status'}
            )
            
            logger.info(f"Transaction completed: {transaction_id}")
            return {'success': True}
        
        except Exception as e:
            logger.error(f"Error completing transaction: {str(e)}")
            return {'success': False, 'error': 'Failed to complete transaction'}
    
    @staticmethod
    def cancel_transaction(transaction_id, reason=None):
        """Cancel a transaction"""
        try:
            from app.utils.aws_dynamodb import DynamoDBManager
            
            db = DynamoDBManager()
            db.update_item(
                Config.DYNAMODB_TRANSACTIONS_TABLE,
                {'transaction_id': {'S': transaction_id}},
                'SET #status = :status, flag_reason = :reason',
                expression_attribute_values={
                    ':status': {'S': TransactionStatus.CANCELLED.value},
                    ':reason': {'S': reason or 'Cancelled by user'}
                },
                expression_attribute_names={'#status': 'status'}
            )
            
            logger.info(f"Transaction cancelled: {transaction_id}")
            return {'success': True}
        
        except Exception as e:
            logger.error(f"Error cancelling transaction: {str(e)}")
            return {'success': False, 'error': 'Failed to cancel transaction'}
