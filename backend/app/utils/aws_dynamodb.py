import boto3
from botocore.exceptions import ClientError
import logging
from app.config import Config

logger = logging.getLogger(__name__)

class DynamoDBManager:
    """AWS DynamoDB management class"""
    
    def __init__(self):
        """Initialize DynamoDB client"""
        try:
            # Try to use local mock if endpoint is not available
            if not Config.AWS_ENDPOINT_URL or 'localhost' in str(Config.AWS_ENDPOINT_URL):
                try:
                    from app.utils.local_dynamodb import LocalDynamoDBMock
                    self.client = LocalDynamoDBMock()
                    logger.info("Using local SQLite-based DynamoDB mock")
                except Exception as e:
                    logger.warning(f"Failed to initialize local mock: {str(e)}, falling back to boto3")
                    self._init_boto3()
            else:
                self._init_boto3()
        except Exception as e:
            logger.error(f"Failed to initialize DynamoDB client: {str(e)}")
            raise
    
    def _init_boto3(self):
        """Initialize boto3 client for AWS"""
        kwargs = {
            'region_name': Config.AWS_REGION,
            'aws_access_key_id': Config.AWS_ACCESS_KEY_ID,
            'aws_secret_access_key': Config.AWS_SECRET_ACCESS_KEY
        }
        if Config.AWS_ENDPOINT_URL:
            kwargs['endpoint_url'] = Config.AWS_ENDPOINT_URL
        
        self.client = boto3.client('dynamodb', **kwargs)
        logger.info("DynamoDB client initialized successfully with boto3")
    
    def put_item(self, table_name, item):
        """Put item into DynamoDB table"""
        try:
            response = self.client.put_item(
                TableName=table_name,
                Item=item
            )
            return response
        except ClientError as e:
            logger.error(f"Error putting item in {table_name}: {str(e)}")
            raise
    
    def get_item(self, table_name, key):
        """Get item from DynamoDB table"""
        try:
            response = self.client.get_item(
                TableName=table_name,
                Key=key
            )
            return response
        except ClientError as e:
            logger.error(f"Error getting item from {table_name}: {str(e)}")
            raise
    
    def update_item(self, table_name, key, update_expression, expression_attribute_values=None, expression_attribute_names=None):
        """Update item in DynamoDB table"""
        try:
            params = {
                'TableName': table_name,
                'Key': key,
                'UpdateExpression': update_expression,
            }
            if expression_attribute_values:
                params['ExpressionAttributeValues'] = expression_attribute_values
            if expression_attribute_names:
                params['ExpressionAttributeNames'] = expression_attribute_names
            
            response = self.client.update_item(**params)
            return response
        except ClientError as e:
            logger.error(f"Error updating item in {table_name}: {str(e)}")
            raise
    
    def delete_item(self, table_name, key):
        """Delete item from DynamoDB table"""
        try:
            response = self.client.delete_item(
                TableName=table_name,
                Key=key
            )
            return response
        except ClientError as e:
            logger.error(f"Error deleting item from {table_name}: {str(e)}")
            raise
    
    def query(self, table_name, key_condition_expression, expression_attribute_values=None, 
              limit=None, exclusive_start_key=None):
        """Query items from DynamoDB table"""
        try:
            params = {
                'TableName': table_name,
                'KeyConditionExpression': key_condition_expression,
            }
            if expression_attribute_values:
                params['ExpressionAttributeValues'] = expression_attribute_values
            if limit:
                params['Limit'] = limit
            if exclusive_start_key:
                params['ExclusiveStartKey'] = exclusive_start_key
            
            response = self.client.query(**params)
            return response
        except ClientError as e:
            logger.error(f"Error querying {table_name}: {str(e)}")
            raise
    
    def scan(self, table_name, filter_expression=None, expression_attribute_values=None, 
             limit=None, exclusive_start_key=None):
        """Scan items from DynamoDB table"""
        try:
            params = {
                'TableName': table_name,
            }
            if filter_expression:
                params['FilterExpression'] = filter_expression
            if expression_attribute_values:
                params['ExpressionAttributeValues'] = expression_attribute_values
            if limit:
                params['Limit'] = limit
            if exclusive_start_key:
                params['ExclusiveStartKey'] = exclusive_start_key
            
            response = self.client.scan(**params)
            return response
        except ClientError as e:
            logger.error(f"Error scanning {table_name}: {str(e)}")
            raise
    
    def create_table(self, table_name, key_schema, attribute_definitions, billing_mode='PAY_PER_REQUEST'):
        """Create DynamoDB table"""
        try:
            params = {
                'TableName': table_name,
                'KeySchema': key_schema,
                'AttributeDefinitions': attribute_definitions,
                'BillingMode': billing_mode,
            }
            
            response = self.client.create_table(**params)
            logger.info(f"Table {table_name} created successfully")
            return response
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceInUseException':
                logger.info(f"Table {table_name} already exists")
            else:
                logger.error(f"Error creating table {table_name}: {str(e)}")
            raise
    
    def delete_table(self, table_name):
        """Delete DynamoDB table"""
        try:
            response = self.client.delete_table(TableName=table_name)
            logger.info(f"Table {table_name} deleted successfully")
            return response
        except ClientError as e:
            logger.error(f"Error deleting table {table_name}: {str(e)}")
            raise
    
    def batch_write_item(self, request_items):
        """Batch write items to DynamoDB"""
        try:
            response = self.client.batch_write_item(RequestItems=request_items)
            return response
        except ClientError as e:
            logger.error(f"Error batch writing items: {str(e)}")
            raise
