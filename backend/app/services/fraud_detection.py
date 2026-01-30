from datetime import datetime, timedelta
from app.config import Config
from app.utils.aws_dynamodb import DynamoDBManager
import logging
import math
import uuid
import json

logger = logging.getLogger(__name__)

class FraudDetectionService:
    """Real-time fraud detection service"""
    
    @staticmethod
    def calculate_fraud_score(user_id, transaction_data):
        """Calculate fraud score for a transaction (0-1 scale)"""
        try:
            fraud_score = 0.0
            weights = {}
            
            # 1. Velocity Check (20% weight)
            velocity_risk = FraudDetectionService._check_velocity(user_id, transaction_data)
            fraud_score += velocity_risk * 0.20
            weights['velocity'] = velocity_risk
            
            # 2. Amount Anomaly (25% weight)
            amount_risk = FraudDetectionService._check_amount_anomaly(user_id, transaction_data)
            fraud_score += amount_risk * 0.25
            weights['amount'] = amount_risk
            
            # 3. Location Anomaly (20% weight)
            location_risk = FraudDetectionService._check_location_anomaly(user_id, transaction_data)
            fraud_score += location_risk * 0.20
            weights['location'] = location_risk
            
            # 4. Time Pattern (15% weight)
            time_risk = FraudDetectionService._check_time_pattern(user_id, transaction_data)
            fraud_score += time_risk * 0.15
            weights['time'] = time_risk
            
            # 5. Device/IP Anomaly (20% weight)
            device_risk = FraudDetectionService._check_device_anomaly(user_id, transaction_data)
            fraud_score += device_risk * 0.20
            weights['device'] = device_risk
            
            logger.info(f"Fraud score calculated for user {user_id}: {fraud_score:.2f}")
            
            return {
                'score': fraud_score,
                'is_risky': fraud_score >= Config.ANOMALY_THRESHOLD,
                'risk_factors': weights,
                'recommendation': FraudDetectionService._get_recommendation(fraud_score)
            }
        
        except Exception as e:
            logger.error(f"Error calculating fraud score: {str(e)}")
            return {'score': 0.5, 'is_risky': False, 'error': str(e)}
    
    @staticmethod
    def _check_velocity(user_id, transaction_data):
        """Check transaction velocity (how many transactions in time window)"""
        try:
            db = DynamoDBManager()
            
            # Query transactions in the last hour
            time_window = datetime.utcnow() - timedelta(seconds=Config.VELOCITY_CHECK_WINDOW)
            
            response = db.scan(
                Config.DYNAMODB_TRANSACTIONS_TABLE,
                filter_expression='user_id = :user_id AND created_at > :time_window',
                expression_attribute_values={
                    ':user_id': user_id,
                    ':time_window': time_window.isoformat()
                }
            )
            
            transaction_count = len(response.get('Items', []))
            
            if transaction_count >= Config.MAX_TRANSACTIONS_PER_HOUR:
                return 0.95  # Very high risk
            elif transaction_count >= Config.MAX_TRANSACTIONS_PER_HOUR * 0.7:
                return 0.70  # High risk
            elif transaction_count >= Config.MAX_TRANSACTIONS_PER_HOUR * 0.4:
                return 0.40  # Medium risk
            else:
                return 0.05  # Low risk
        
        except Exception as e:
            logger.error(f"Error in velocity check: {str(e)}")
            return 0.30
    
    @staticmethod
    def _check_amount_anomaly(user_id, transaction_data):
        """Check if transaction amount is anomalous"""
        try:
            amount = transaction_data.get('amount', 0)
            
            # Large transaction threshold
            if amount >= Config.LARGE_TRANSACTION_THRESHOLD:
                return 0.70  # High risk for large amounts
            
            # Get user's typical transaction amounts
            db = DynamoDBManager()
            response = db.scan(
                Config.DYNAMODB_TRANSACTIONS_TABLE,
                filter_expression='user_id = :user_id AND #status = :status',
                expression_attribute_values={
                    ':user_id': user_id,
                    ':status': 'completed'
                },
                expression_attribute_names={'#status': 'status'}
            )
            
            completed_transactions = response.get('Items', [])
            
            if not completed_transactions:
                return 0.20  # First transaction - moderate risk
            
            # Calculate statistics
            amounts = [float(t.get('amount', {}).get('N', 0)) for t in completed_transactions[-30:]]
            avg_amount = sum(amounts) / len(amounts) if amounts else amount
            
            # Calculate standard deviation
            if len(amounts) > 1:
                variance = sum((x - avg_amount) ** 2 for x in amounts) / len(amounts)
                std_dev = math.sqrt(variance)
                
                # If transaction is > 3 standard deviations from mean
                if std_dev > 0:
                    z_score = abs((amount - avg_amount) / std_dev)
                    return min(z_score / 5, 1.0)  # Normalize to 0-1 scale
            
            return 0.30
        
        except Exception as e:
            logger.error(f"Error in amount anomaly check: {str(e)}")
            return 0.30
    
    @staticmethod
    def _check_location_anomaly(user_id, transaction_data):
        """Check if transaction location is anomalous"""
        try:
            transaction_location = transaction_data.get('location', {})
            
            if not transaction_location:
                return 0.15  # Low risk if no location data
            
            # In real system, check against user's known locations
            # For now, return low risk
            return 0.10
        
        except Exception as e:
            logger.error(f"Error in location anomaly check: {str(e)}")
            return 0.20
    
    @staticmethod
    def _check_time_pattern(user_id, transaction_data):
        """Check if transaction time matches user's pattern"""
        try:
            transaction_time = datetime.fromisoformat(transaction_data.get('created_at', datetime.utcnow().isoformat()))
            hour = transaction_time.hour
            day_of_week = transaction_time.weekday()
            
            # Check if transaction is at unusual time
            unusual_hours = [2, 3, 4, 5]  # 2 AM - 5 AM
            unusual_days = [5, 6]  # Saturday, Sunday
            
            if hour in unusual_hours:
                return 0.50
            elif day_of_week in unusual_days:
                return 0.25
            else:
                return 0.10
        
        except Exception as e:
            logger.error(f"Error in time pattern check: {str(e)}")
            return 0.20
    
    @staticmethod
    def _check_device_anomaly(user_id, transaction_data):
        """Check if transaction device/IP is anomalous"""
        try:
            current_device = transaction_data.get('device_id', '')
            current_ip = transaction_data.get('ip_address', '')
            
            if not current_device or not current_ip:
                return 0.25
            
            # In real system, check against user's known devices
            # For now, return low risk for returning devices
            return 0.10
        
        except Exception as e:
            logger.error(f"Error in device anomaly check: {str(e)}")
            return 0.20
    
    @staticmethod
    def _get_recommendation(fraud_score):
        """Get recommendation based on fraud score"""
        if fraud_score >= 0.90:
            return "BLOCK_IMMEDIATELY"
        elif fraud_score >= Config.ANOMALY_THRESHOLD:
            return "REQUIRE_VERIFICATION"
        elif fraud_score >= 0.60:
            return "MONITOR_CLOSELY"
        else:
            return "ALLOW"
    
    @staticmethod
    def create_fraud_alert(user_id, transaction_id, fraud_score, reason):
        """Create fraud alert in DynamoDB"""
        try:
            db = DynamoDBManager()
            alert_id = str(uuid.uuid4())
            
            alert_data = {
                'alert_id': {'S': alert_id},
                'user_id': {'S': user_id},
                'transaction_id': {'S': transaction_id},
                'fraud_score': {'N': str(fraud_score)},
                'reason': {'S': reason},
                'created_at': {'S': datetime.utcnow().isoformat()},
                'status': {'S': 'active'},
                'reviewed': {'BOOL': False},
            }
            
            db.put_item(Config.DYNAMODB_FRAUD_ALERTS_TABLE, alert_data)
            logger.warning(f"Fraud alert created: {alert_id}")
            
            return {'success': True, 'alert_id': alert_id}
        
        except Exception as e:
            logger.error(f"Error creating fraud alert: {str(e)}")
            return {'success': False, 'error': str(e)}
