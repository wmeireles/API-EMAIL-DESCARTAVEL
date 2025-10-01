import os

class Config:
    # Configurações básicas
    DEFAULT_EXPIRY_HOURS = int(os.getenv('DEFAULT_EXPIRY_HOURS', 1))
    MAX_EXPIRY_HOURS = int(os.getenv('MAX_EXPIRY_HOURS', 24))
    MIN_EXPIRY_HOURS = float(os.getenv('MIN_EXPIRY_HOURS', 0.1))
    
    # Limites de segurança
    MAX_EMAILS_PER_IP = int(os.getenv('MAX_EMAILS_PER_IP', 10))
    MAX_SUBJECT_LENGTH = int(os.getenv('MAX_SUBJECT_LENGTH', 200))
    MAX_BODY_LENGTH = int(os.getenv('MAX_BODY_LENGTH', 5000))
    
    # Limpeza automática
    CLEANUP_INTERVAL = int(os.getenv('CLEANUP_INTERVAL', 300))  # 5 minutos
    
    # Domínio do email
    EMAIL_DOMAIN = os.getenv('EMAIL_DOMAIN', 'tempmail.com')
    
    # Flask
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))