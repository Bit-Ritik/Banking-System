from datetime import datetime
import uuid
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class TransactionType(Enum):
    """Transaction types"""
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER = "transfer"
    PAYMENT = "payment"
    LOAN = "loan"
    INVESTMENT = "investment"

class TransactionStatus(Enum):
    """Transaction statuses"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    FRAUD_DETECTED = "fraud_detected"
    REVIEW_REQUIRED = "review_required"

class Transaction:
    """Transaction model for banking system"""
    
    def __init__(self, user_id=None, transaction_id=None, amount=None, currency='USD',
                 transaction_type=None, status=None, description=None, recipient_id=None,
                 source_account=None, destination_account=None, created_at=None):
        self.transaction_id = transaction_id or str(uuid.uuid4())
        self.user_id = user_id
        self.amount = amount
        self.currency = currency
        self.transaction_type = transaction_type
        self.status = status or TransactionStatus.PENDING.value
        self.description = description
        self.recipient_id = recipient_id
        self.source_account = source_account
        self.destination_account = destination_account
        self.created_at = created_at or datetime.utcnow().isoformat()
        self.completed_at = None
        self.fraud_score = 0.0
        self.is_flagged = False
        self.flag_reason = None
        self.metadata = {}
        self.validation_errors = []
    
    def to_dict(self):
        """Convert transaction to dictionary"""
        return {
            'transaction_id': self.transaction_id,
            'user_id': self.user_id,
            'amount': self.amount,
            'currency': self.currency,
            'transaction_type': self.transaction_type,
            'status': self.status,
            'description': self.description,
            'recipient_id': self.recipient_id,
            'source_account': self.source_account,
            'destination_account': self.destination_account,
            'created_at': self.created_at,
            'completed_at': self.completed_at,
            'fraud_score': self.fraud_score,
            'is_flagged': self.is_flagged,
            'flag_reason': self.flag_reason,
            'metadata': self.metadata,
        }
    
    def from_dict(self, data):
        """Load transaction from dictionary"""
        for key, value in data.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def validate(self):
        """Validate transaction"""
        self.validation_errors = []
        
        if not self.user_id:
            self.validation_errors.append("User ID is required")
        
        if not self.amount or self.amount <= 0:
            self.validation_errors.append("Amount must be positive")
        
        if not self.transaction_type:
            self.validation_errors.append("Transaction type is required")
        
        if self.transaction_type == TransactionType.TRANSFER.value and not self.recipient_id:
            self.validation_errors.append("Recipient ID is required for transfers")
        
        return len(self.validation_errors) == 0
    
    @staticmethod
    def save(transaction, table_name=None):
        """Save transaction to DynamoDB"""
        from app.config import Config
        from app.utils.aws_dynamodb import DynamoDBManager
        
        if table_name is None:
            table_name = Config.DYNAMODB_TRANSACTIONS_TABLE
        
        db = DynamoDBManager()
        transaction_data = {
            'transaction_id': {'S': transaction.transaction_id},
            'user_id': {'S': transaction.user_id},
            'amount': {'N': str(transaction.amount)},
            'currency': {'S': transaction.currency},
            'transaction_type': {'S': transaction.transaction_type},
            'status': {'S': transaction.status},
            'description': {'S': transaction.description or ''},
            'recipient_id': {'S': transaction.recipient_id or ''},
            'source_account': {'S': transaction.source_account or ''},
            'destination_account': {'S': transaction.destination_account or ''},
            'created_at': {'S': transaction.created_at},
            'completed_at': {'S': transaction.completed_at or ''},
            'fraud_score': {'N': str(transaction.fraud_score)},
            'is_flagged': {'BOOL': transaction.is_flagged},
            'flag_reason': {'S': transaction.flag_reason or ''},
        }
        
        try:
            db.put_item(table_name, transaction_data)
            logger.info(f"Transaction {transaction.transaction_id} saved successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to save transaction: {str(e)}")
            return False
    
    @staticmethod
    def get_by_id(transaction_id, table_name=None):
        """Get transaction by ID"""
        from app.config import Config
        from app.utils.aws_dynamodb import DynamoDBManager
        
        if table_name is None:
            table_name = Config.DYNAMODB_TRANSACTIONS_TABLE
        
        db = DynamoDBManager()
        try:
            response = db.get_item(table_name, {'transaction_id': {'S': transaction_id}})
            if response.get('Item'):
                transaction = Transaction()
                transaction.from_dict(response['Item'])
                return transaction
            return None
        except Exception as e:
            logger.error(f"Failed to get transaction: {str(e)}")
            return None
    
    @staticmethod
    def get_user_transactions(user_id, limit=50, table_name=None):
        """Get all transactions for a user"""
        from app.config import Config
        from app.utils.aws_dynamodb import DynamoDBManager
        
        if table_name is None:
            table_name = Config.DYNAMODB_TRANSACTIONS_TABLE
        
        db = DynamoDBManager()
        try:
            response = db.query(table_name, 
                              key_condition_expression='user_id = :user_id',
                              expression_attribute_values={':user_id': user_id},
                              limit=limit)
            
            transactions = []
            for item in response.get('Items', []):
                transaction = Transaction()
                transaction.from_dict(item)
                transactions.append(transaction)
            
            return transactions
        except Exception as e:
            logger.error(f"Failed to get user transactions: {str(e)}")
            return []
