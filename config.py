# config.py

import os

class Config:
    # Flask Secret Key (CRITICAL: Change this immediately for production!)
    SECRET_KEY = 'a_very_secure_and_random_secret_key_for_session'

    # MySQL Database Configuration
    # CORRECTED: Password field is now empty based on your system configuration.
    # URI Format: mysql+pymysql://username:@localhost/database
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:@localhost/certificate_portal_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Simple Admin Credentials (For DEMO PURPOSES ONLY. Use a database for real apps!)
    ADMIN_USERNAME = 'admin'
    ADMIN_PASSWORD = 'securepassword123' 

    # Paths
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Path to your certificate background document (Now PDF)
    CERTIFICATE_TEMPLATE_PATH = os.path.join(BASE_DIR, 'static', 'images', 'template.pdf')
    
    # Folder where generated certificates are stored
    CERTIFICATES_FOLDER = os.path.join(BASE_DIR, 'static', 'certificates')
