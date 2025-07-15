import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """
    Configuration class for HousingWire scraper
    """
    
    # Base URLs
    SITEMAP_INDEX_URL = "https://www.housingwire.com/sitemap_index.xml"
    BASE_URL = "https://www.housingwire.com"
    
    # Authentication options
    USERNAME: Optional[str] = None
    PASSWORD: Optional[str] = None
    EMAIL: Optional[str] = None
    TOKEN: Optional[str] = None
    TOKEN_URL: Optional[str] = None  # Full token-based login URL
    SESSION_FILE: Optional[str] = "session_data.txt"
    
    # Scraping settings
    DELAY_BETWEEN_REQUESTS = 2  # seconds
    MAX_RETRIES = 3
    REQUEST_TIMEOUT = 30  # seconds
    
    # Output settings
    OUTPUT_FILENAME = "housingwire_articles.csv"
    
    @classmethod
    def load_from_env(cls):
        """
        Load configuration from environment variables (including .env file)
        """
        cls.USERNAME = os.getenv('HOUSINGWIRE_USERNAME')
        cls.PASSWORD = os.getenv('HOUSINGWIRE_PASSWORD')
        cls.EMAIL = os.getenv('HOUSINGWIRE_EMAIL')
        cls.TOKEN = os.getenv('HOUSINGWIRE_TOKEN')
        cls.TOKEN_URL = os.getenv('HOUSINGWIRE_TOKEN_URL')
        cls.SESSION_FILE = os.getenv('HOUSINGWIRE_SESSION_FILE', 'session_data.txt')
        
        # Optional: Override delay from environment
        delay = os.getenv('HOUSINGWIRE_DELAY')
        if delay:
            try:
                cls.DELAY_BETWEEN_REQUESTS = float(delay)
            except ValueError:
                pass
    
    @classmethod
    def load_from_file(cls, config_file: str = "config.txt"):
        """
        Load configuration from a simple text file
        Format:
        username=your_username
        password=your_password
        email=your_email
        token=your_token
        token_url=https://housingwire.com/login?token=xyz
        session_file=my_session.txt
        delay=2
        """
        if not os.path.exists(config_file):
            return
        
        try:
            with open(config_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip().lower()
                        value = value.strip()
                        
                        if key == 'username':
                            cls.USERNAME = value
                        elif key == 'password':
                            cls.PASSWORD = value
                        elif key == 'email':
                            cls.EMAIL = value
                        elif key == 'token':
                            cls.TOKEN = value
                        elif key == 'token_url':
                            cls.TOKEN_URL = value
                        elif key == 'session_file':
                            cls.SESSION_FILE = value
                        elif key == 'delay':
                            try:
                                cls.DELAY_BETWEEN_REQUESTS = float(value)
                            except ValueError:
                                pass
        except Exception as e:
            print(f"Error loading config file: {e}")
    
    @classmethod
    def has_credentials(cls) -> bool:
        """
        Check if any authentication credentials are available
        """
        return bool(
            cls.USERNAME or 
            cls.EMAIL or 
            cls.TOKEN or 
            cls.TOKEN_URL or
            (cls.SESSION_FILE and os.path.exists(cls.SESSION_FILE))
        )
    
    @classmethod
    def get_auth_method(cls) -> str:
        """
        Determine which authentication method to use
        """
        if cls.TOKEN_URL:
            return "token_url"
        elif cls.EMAIL and cls.TOKEN:
            return "email_token"
        elif cls.USERNAME and cls.PASSWORD:
            return "username_password"
        elif cls.SESSION_FILE and os.path.exists(cls.SESSION_FILE):
            return "session_file"
        else:
            return "none" 