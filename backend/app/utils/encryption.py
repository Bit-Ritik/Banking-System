from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf import pbkdf2
from cryptography.hazmat.backends import default_backend
import base64
import os
import logging
from app.config import Config

logger = logging.getLogger(__name__)

class EncryptionManager:
    """Encryption and decryption management"""
    
    def __init__(self, secret_key=None):
        """Initialize encryption manager"""
        if secret_key is None:
            secret_key = Config.JWT_SECRET_KEY.encode() if isinstance(Config.JWT_SECRET_KEY, str) else Config.JWT_SECRET_KEY
        
        self.secret_key = secret_key
        self.cipher_suite = self._get_cipher_suite()
    
    def _get_cipher_suite(self):
        """Get Fernet cipher suite from secret key"""
        try:
            # Derive key from secret using PBKDF2
            salt = b'banking-system-salt'  # In production, use a random salt and store it
            kdf = pbkdf2.PBKDF2(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
                backend=default_backend()
            )
            key = base64.urlsafe_b64encode(kdf.derive(self.secret_key))
            return Fernet(key)
        except Exception as e:
            logger.error(f"Failed to create cipher suite: {str(e)}")
            raise
    
    def encrypt(self, data):
        """Encrypt data"""
        try:
            if isinstance(data, str):
                data = data.encode()
            encrypted_data = self.cipher_suite.encrypt(data)
            return encrypted_data.decode()
        except Exception as e:
            logger.error(f"Encryption failed: {str(e)}")
            raise
    
    def decrypt(self, encrypted_data):
        """Decrypt data"""
        try:
            if isinstance(encrypted_data, str):
                encrypted_data = encrypted_data.encode()
            decrypted_data = self.cipher_suite.decrypt(encrypted_data)
            return decrypted_data.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {str(e)}")
            raise
    
    def encrypt_json(self, json_data):
        """Encrypt JSON data"""
        import json
        try:
            json_str = json.dumps(json_data)
            return self.encrypt(json_str)
        except Exception as e:
            logger.error(f"JSON encryption failed: {str(e)}")
            raise
    
    def decrypt_json(self, encrypted_data):
        """Decrypt JSON data"""
        import json
        try:
            decrypted_str = self.decrypt(encrypted_data)
            return json.loads(decrypted_str)
        except Exception as e:
            logger.error(f"JSON decryption failed: {str(e)}")
            raise

def encrypt_data(data, secret_key=None):
    """Helper function to encrypt data"""
    manager = EncryptionManager(secret_key)
    return manager.encrypt(data)

def decrypt_data(encrypted_data, secret_key=None):
    """Helper function to decrypt data"""
    manager = EncryptionManager(secret_key)
    return manager.decrypt(encrypted_data)
