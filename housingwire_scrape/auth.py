import requests
import time
import re
from urllib.parse import urljoin, urlparse, parse_qs
from bs4 import BeautifulSoup, Tag
from .utils import create_session

class HousingWireAuth:
    """
    Handles passwordless token-based authentication for HousingWire
    """
    
    def __init__(self, session=None):
        self.session = session or create_session()
        self.is_authenticated = False
        self.login_url = "https://www.housingwire.com/wp-login.php"
        self.base_url = "https://www.housingwire.com"
        
    def get_login_page(self):
        """
        Get the login page to extract any necessary tokens or nonces
        """
        try:
            response = self.session.get(self.login_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract common WordPress nonces and tokens
            nonce = soup.find('input', {'name': '_wpnonce'})
            nonce_value = nonce.get('value') if nonce and isinstance(nonce, Tag) else ''
            
            # Look for other potential tokens
            redirect_to = soup.find('input', {'name': 'redirect_to'})
            redirect_value = redirect_to.get('value') if redirect_to and isinstance(redirect_to, Tag) else self.base_url
            
            return {
                'nonce': nonce_value,
                'redirect_to': redirect_value,
                'cookies': dict(self.session.cookies)
            }
        except Exception as e:
            print(f"Error getting login page: {e}")
            return None
    
    def login_with_token(self, token_url):
        """
        Login using a token-based URL (magic link, email token, etc.)
        """
        try:
            print(f"Attempting login with token URL: {token_url}")
            
            # Visit the token URL
            response = self.session.get(token_url, timeout=30, allow_redirects=True)
            response.raise_for_status()
            
            # Check if we're now authenticated
            if self.check_authentication():
                print("Successfully authenticated with token!")
                return True
            else:
                print("Token authentication failed")
                return False
                
        except Exception as e:
            print(f"Error during token authentication: {e}")
            return False
    
    def login_with_email_token(self, email, token):
        """
        Login using email and token combination
        """
        try:
            # Get login page first
            login_data = self.get_login_page()
            if not login_data:
                return False
            
            # Prepare login form data
            form_data = {
                'log': email,
                'pwd': token,  # Token as password
                '_wpnonce': login_data['nonce'],
                'redirect_to': login_data['redirect_to'],
                'wp-submit': 'Log In'
            }
            
            # Submit login form
            response = self.session.post(
                self.login_url,
                data=form_data,
                timeout=30,
                allow_redirects=True
            )
            response.raise_for_status()
            
            # Check if login was successful
            if self.check_authentication():
                print("Successfully authenticated with email and token!")
                return True
            else:
                print("Email/token authentication failed")
                return False
                
        except Exception as e:
            print(f"Error during email/token authentication: {e}")
            return False
    
    def check_authentication(self):
        """
        Check if the current session is authenticated
        """
        try:
            # Try to access a page that requires authentication
            response = self.session.get(self.base_url, timeout=30)
            
            # Check for authentication indicators in the response
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for logout link (indicates we're logged in)
            logout_link = soup.find('a', href=re.compile(r'logout|log-out|sign-out'))
            if logout_link:
                self.is_authenticated = True
                return True
            
            # Look for user-specific elements
            user_menu = soup.find('div', class_=re.compile(r'user|account|profile'))
            if user_menu:
                self.is_authenticated = True
                return True
            
            # Check cookies for authentication tokens
            auth_cookies = ['wordpress_logged_in', 'auth_token', 'session_id']
            for cookie_name in auth_cookies:
                if cookie_name in self.session.cookies:
                    self.is_authenticated = True
                    return True
            
            return False
            
        except Exception as e:
            print(f"Error checking authentication: {e}")
            return False
    
    def get_session_info(self):
        """
        Get current session information
        """
        return {
            'is_authenticated': self.is_authenticated,
            'cookies': dict(self.session.cookies),
            'headers': dict(self.session.headers)
        }
    
    def save_session(self, filename='session_data.txt'):
        """
        Save session data for later use
        """
        try:
            session_data = self.get_session_info()
            with open(filename, 'w') as f:
                f.write(f"is_authenticated={session_data['is_authenticated']}\n")
                for cookie_name, cookie_value in session_data['cookies'].items():
                    f.write(f"cookie_{cookie_name}={cookie_value}\n")
            print(f"Session saved to {filename}")
        except Exception as e:
            print(f"Error saving session: {e}")
    
    def load_session(self, filename='session_data.txt'):
        """
        Load session data from file
        """
        try:
            with open(filename, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('cookie_'):
                        cookie_name = line.split('=')[0].replace('cookie_', '')
                        cookie_value = '='.join(line.split('=')[1:])
                        self.session.cookies.set(cookie_name, cookie_value)
            
            # Check if loaded session is still valid
            if self.check_authentication():
                # print("Successfully loaded and validated session")
                return True
            else:
                # print("Loaded session is invalid or expired")
                return False
                
        except FileNotFoundError:
            print(f"Session file {filename} not found")
            return False
        except Exception as e:
            print(f"Error loading session: {e}")
            return False
    
    def refresh_session(self):
        """
        Refresh the current session if needed
        """
        try:
            # Visit the main page to refresh session
            response = self.session.get(self.base_url, timeout=30)
            response.raise_for_status()
            
            # Check if session is still valid
            return self.check_authentication()
            
        except Exception as e:
            print(f"Error refreshing session: {e}")
            return False 