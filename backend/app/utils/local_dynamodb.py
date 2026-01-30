import sqlite3
import json
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

class LocalDynamoDBMock:
    """SQLite-based mock for DynamoDB that allows offline development"""
    
    def __init__(self):
        """Initialize local SQLite database"""
        import os
        # Store database in backend directory
        self.db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "banking_system.db")
        self._init_database()
    
    def _init_database(self):
        """Initialize all tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS banking_users (
                user_id TEXT PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                full_name TEXT,
                phone TEXT,
                address TEXT,
                status TEXT,
                kyc_verified INTEGER,
                kyc_doc_id TEXT,
                aml_risk_level TEXT,
                created_at TEXT,
                updated_at TEXT,
                last_login TEXT,
                failed_login_attempts INTEGER,
                account_locked INTEGER,
                lockout_until TEXT,
                two_factor_enabled INTEGER,
                two_factor_method TEXT,
                two_factor_secret TEXT,
                profile_image_url TEXT,
                data JSON
            )
        ''')
        
        # Transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS banking_transactions (
                transaction_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                type TEXT,
                amount REAL,
                currency TEXT,
                description TEXT,
                status TEXT,
                timestamp TEXT,
                data JSON,
                FOREIGN KEY (user_id) REFERENCES banking_users(user_id)
            )
        ''')
        
        # Compliance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS banking_compliance (
                compliance_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                check_type TEXT,
                status TEXT,
                result TEXT,
                timestamp TEXT,
                data JSON,
                FOREIGN KEY (user_id) REFERENCES banking_users(user_id)
            )
        ''')
        
        # Fraud alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS banking_fraud_alerts (
                alert_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                alert_type TEXT,
                severity TEXT,
                description TEXT,
                timestamp TEXT,
                resolved INTEGER,
                data JSON,
                FOREIGN KEY (user_id) REFERENCES banking_users(user_id)
            )
        ''')
        
        # Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS banking_sessions (
                session_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                ip_address TEXT,
                user_agent TEXT,
                created_at TEXT,
                expires_at TEXT,
                data JSON,
                FOREIGN KEY (user_id) REFERENCES banking_users(user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Local DynamoDB mock initialized")
    
    def put_item(self, table_name: str = None, item: Dict[str, Any] = None, TableName: str = None, Item: Dict[str, Any] = None):
        """Put item into table - accepts both boto3 style (TableName) and lowercase style"""
        # Handle both parameter naming conventions
        table_name = table_name or TableName
        item = item or Item
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Convert DynamoDB format to flat format
            flat_item = self._convert_from_dynamodb(item)
            
            # Get column names from table
            columns = self._get_table_columns(cursor, table_name)
            
            # Build insert/update query
            placeholders = ','.join(['?' for _ in flat_item.keys()])
            column_names = ','.join(flat_item.keys())
            
            query = f'INSERT OR REPLACE INTO "{table_name}" ({column_names}) VALUES ({placeholders})'
            cursor.execute(query, list(flat_item.values()))
            
            conn.commit()
            conn.close()
            logger.info(f"Item inserted into {table_name}")
            return {'ResponseMetadata': {'HTTPStatusCode': 200}}
        except Exception as e:
            logger.error(f"Error putting item in {table_name}: {str(e)}")
            raise
    
    def get_item(self, table_name: str = None, key: Dict[str, Any] = None, TableName: str = None, Key: Dict[str, Any] = None):
        """Get item from table - accepts both boto3 style and lowercase style"""
        # Handle both parameter naming conventions
        table_name = table_name or TableName
        key = key or Key
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            flat_key = self._convert_from_dynamodb(key)
            where_clause = ' AND '.join([f"{k}=?" for k in flat_key.keys()])
            
            query = f'SELECT * FROM "{table_name}" WHERE {where_clause}'
            cursor.execute(query, list(flat_key.values()))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                columns = [desc[0] for desc in cursor.description]
                item = dict(zip(columns, result))
                return {'Item': self._convert_to_dynamodb(item)}
            else:
                return {'Item': {}}
        except Exception as e:
            logger.error(f"Error getting item from {table_name}: {str(e)}")
            raise
    
    def query(self, table_name: str = None, key_condition_expression: str = None, expression_attribute_values: Dict[str, Any] = None, TableName: str = None, KeyConditionExpression: str = None, ExpressionAttributeValues: Dict[str, Any] = None):
        """Query items from table - accepts both boto3 style and lowercase style"""
        # Handle both parameter naming conventions
        table_name = table_name or TableName
        key_condition_expression = key_condition_expression or KeyConditionExpression
        expression_attribute_values = expression_attribute_values or ExpressionAttributeValues
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Simple query implementation - just check for email
            if 'email' in key_condition_expression:
                where_clause = "WHERE email = ?"
                value = expression_attribute_values[':email']
                
                query = f'SELECT * FROM "{table_name}" {where_clause}'
                cursor.execute(query, [value])
                
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                conn.close()
                
                items = []
                if rows and columns:
                    for row in rows:
                        item = dict(zip(columns, row))
                        items.append(self._convert_to_dynamodb(item))
                
                return {'Items': items}
            else:
                conn.close()
                return {'Items': []}
        except Exception as e:
            logger.error(f"Error querying {table_name}: {str(e)}")
            raise
    
    def scan(self, table_name: str = None, filter_expression: str = None, expression_attribute_values: Dict[str, Any] = None, TableName: str = None, FilterExpression: str = None, ExpressionAttributeValues: Dict[str, Any] = None):
        """Scan items from table - accepts both boto3 style and lowercase style"""
        # Handle both parameter naming conventions
        table_name = table_name or TableName
        filter_expression = filter_expression or FilterExpression
        expression_attribute_values = expression_attribute_values or ExpressionAttributeValues
        
        logger.info(f"SCAN called with table_name={table_name}")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Simple scan implementation - handle email and username filters
            if filter_expression and expression_attribute_values:
                if 'email' in filter_expression:
                    where_clause = "WHERE email = ?"
                    value = expression_attribute_values[':email']
                elif 'username' in filter_expression:
                    where_clause = "WHERE username = ?"
                    value = expression_attribute_values[':username']
                else:
                    where_clause = ""
                    value = None
                
                if where_clause:
                    query = f'SELECT * FROM "{table_name}" {where_clause}'
                    cursor.execute(query, [value])
                else:
                    query = f'SELECT * FROM "{table_name}"'
                    cursor.execute(query)
            else:
                query = f'SELECT * FROM "{table_name}"'
                cursor.execute(query)
            
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            conn.close()
            
            items = []
            if rows and columns:
                for row in rows:
                    item = dict(zip(columns, row))
                    items.append(self._convert_to_dynamodb(item))
            
            return {'Items': items}
        except Exception as e:
            logger.error(f"Error scanning {table_name}: {str(e)}")
            raise
    
    def update_item(self, table_name: str = None, key: Dict[str, Any] = None, update_expression: str = None, 
                   expression_attribute_values: Dict[str, Any] = None, expression_attribute_names: Dict[str, str] = None,
                   TableName: str = None, Key: Dict[str, Any] = None, UpdateExpression: str = None,
                   ExpressionAttributeValues: Dict[str, Any] = None, ExpressionAttributeNames: Dict[str, str] = None):
        """Update item in table - accepts both boto3 style and lowercase style"""
        # Handle both parameter naming conventions
        table_name = table_name or TableName
        key = key or Key
        update_expression = update_expression or UpdateExpression
        expression_attribute_values = expression_attribute_values or ExpressionAttributeValues
        expression_attribute_names = expression_attribute_names or ExpressionAttributeNames
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            flat_key = self._convert_from_dynamodb(key)
            
            # Build update clause
            if expression_attribute_values:
                flat_values = self._convert_from_dynamodb(expression_attribute_values)
                set_clause = ', '.join([f"{k.replace(':', '')}=?" for k in flat_values.keys()])
                where_clause = ' AND '.join([f"{k}=?" for k in flat_key.keys()])
                
                values = list(flat_values.values()) + list(flat_key.values())
                query = f'UPDATE "{table_name}" SET {set_clause} WHERE {where_clause}'
                cursor.execute(query, values)
            
            conn.commit()
            conn.close()
            return {'ResponseMetadata': {'HTTPStatusCode': 200}}
        except Exception as e:
            logger.error(f"Error updating item in {table_name}: {str(e)}")
            raise
    
    def delete_item(self, table_name: str = None, key: Dict[str, Any] = None, TableName: str = None, Key: Dict[str, Any] = None):
        """Delete item from table - accepts both boto3 style and lowercase style"""
        # Handle both parameter naming conventions
        table_name = table_name or TableName
        key = key or Key
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            flat_key = self._convert_from_dynamodb(key)
            where_clause = ' AND '.join([f"{k}=?" for k in flat_key.keys()])
            
            query = f'DELETE FROM "{table_name}" WHERE {where_clause}'
            cursor.execute(query, list(flat_key.values()))
            
            conn.commit()
            conn.close()
            return {'ResponseMetadata': {'HTTPStatusCode': 200}}
        except Exception as e:
            logger.error(f"Error deleting item from {table_name}: {str(e)}")
            raise
    
    def _convert_from_dynamodb(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Convert DynamoDB format to flat Python format"""
        result = {}
        for key, value in item.items():
            if isinstance(value, dict):
                if 'S' in value:
                    result[key] = value['S']
                elif 'N' in value:
                    result[key] = float(value['N'])
                elif 'BOOL' in value:
                    result[key] = 1 if value['BOOL'] else 0
                else:
                    result[key] = value
            else:
                result[key] = value
        return result
    
    def _convert_to_dynamodb(self, item: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """Convert flat Python format to DynamoDB format"""
        result = {}
        for key, value in item.items():
            if isinstance(value, str):
                result[key] = {'S': value}
            elif isinstance(value, (int, float)):
                result[key] = {'N': str(value)}
            elif isinstance(value, bool):
                result[key] = {'BOOL': value}
            else:
                result[key] = {'S': str(value) if value is not None else ''}
        return result
    
    def _get_table_columns(self, cursor, table_name: str) -> List[str]:
        """Get column names from table"""
        cursor.execute(f'PRAGMA table_info("{table_name}")')
        return [row[1] for row in cursor.fetchall()]
