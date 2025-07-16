#!/usr/bin/env python3
"""
Test script to demonstrate authentication priority system
"""

import os
import tempfile
from housingwire_scrape.config import Config
from housingwire_scrape.auth import HousingWireAuth

def test_auth_priority():
    """Test the authentication priority system"""
    
    print("🔐 Testing Authentication Priority System")
    print("=" * 50)
    
    # Test 1: No credentials
    print("\n1️⃣ Testing with no credentials:")
    Config.USERNAME = None
    Config.PASSWORD = None
    Config.EMAIL = None
    Config.TOKEN = None
    Config.TOKEN_URL = None
    Config.SESSION_FILE = None
    
    auth_method = Config.get_auth_method()
    print(f"   Auth method: {auth_method}")
    assert auth_method == "none", f"Expected 'none', got '{auth_method}'"
    
    # Test 2: Only token URL
    print("\n2️⃣ Testing with only token URL:")
    Config.TOKEN_URL = "https://example.com/token"
    auth_method = Config.get_auth_method()
    print(f"   Auth method: {auth_method}")
    assert auth_method == "token_url", f"Expected 'token_url', got '{auth_method}'"
    
    # Test 3: Token URL + session file (should prioritize session file)
    print("\n3️⃣ Testing with token URL + session file (should prioritize session file):")
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("test session data")
        session_file = f.name
    
    Config.SESSION_FILE = session_file
    auth_method = Config.get_auth_method()
    print(f"   Auth method: {auth_method}")
    assert auth_method == "session_file", f"Expected 'session_file', got '{auth_method}'"
    
    # Clean up
    os.unlink(session_file)
    
    # Test 4: Email + token
    print("\n4️⃣ Testing with email + token:")
    Config.TOKEN_URL = None
    Config.SESSION_FILE = None
    Config.EMAIL = "test@example.com"
    Config.TOKEN = "test_token"
    auth_method = Config.get_auth_method()
    print(f"   Auth method: {auth_method}")
    assert auth_method == "email_token", f"Expected 'email_token', got '{auth_method}'"
    
    # Test 5: All methods available (should prioritize session file)
    print("\n5️⃣ Testing with all methods available (should prioritize session file):")
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("test session data")
        session_file = f.name
    
    Config.SESSION_FILE = session_file
    Config.TOKEN_URL = "https://example.com/token"
    Config.EMAIL = "test@example.com"
    Config.TOKEN = "test_token"
    Config.USERNAME = "testuser"
    Config.PASSWORD = "testpass"
    
    auth_method = Config.get_auth_method()
    print(f"   Auth method: {auth_method}")
    assert auth_method == "session_file", f"Expected 'session_file', got '{auth_method}'"
    
    # Clean up
    os.unlink(session_file)
    
    print("\n✅ All authentication priority tests passed!")
    print("\n📋 Authentication Priority Order:")
    print("   1. Session File (highest priority)")
    print("   2. Token URL")
    print("   3. Email + Token")
    print("   4. Username + Password")
    print("   5. No Authentication")

if __name__ == "__main__":
    test_auth_priority() 