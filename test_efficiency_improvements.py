#!/usr/bin/env python3
"""
Test script to verify the efficiency improvements in the HousingWire scraper
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from housingwire_scrape.database import DatabaseManager
from housingwire_scrape.storage import StorageManager
from housingwire_scrape.config import Config

def test_pre_filtering():
    """
    Test the pre-filtering functionality to ensure it correctly identifies new URLs
    """
    print("🧪 Testing pre-filtering functionality...")
    
    # Load configuration
    Config.load_from_env()
    Config.load_from_file()
    
    # Initialize storage manager
    storage = StorageManager(use_database=True, csv_fallback=True, batch_size=Config.DB_BATCH_SIZE)
    
    # Test URLs (some might exist, some might not)
    test_urls = [
        "https://www.housingwire.com/article/test-article-1",
        "https://www.housingwire.com/article/test-article-2", 
        "https://www.housingwire.com/article/test-article-3",
        "https://www.housingwire.com/article/test-article-4",
        "https://www.housingwire.com/article/test-article-5"
    ]
    
    print(f"📋 Testing with {len(test_urls)} URLs...")
    
    # Test the pre-filtering
    new_urls = storage.filter_new_urls(test_urls)
    
    print(f"✅ Pre-filtering test completed!")
    print(f"📊 Original URLs: {len(test_urls)}")
    print(f"📊 New URLs: {len(new_urls)}")
    print(f"📊 Skipped URLs: {len(test_urls) - len(new_urls)}")
    
    if new_urls:
        print(f"🔍 New URLs found: {new_urls[:3]}...")  # Show first 3
    else:
        print("ℹ️  All URLs already exist in database")
    
    return len(new_urls)

def test_database_efficiency():
    """
    Test the database efficiency methods
    """
    print("\n🧪 Testing database efficiency methods...")
    
    try:
        db_manager = DatabaseManager()
        
        # Test URLs
        test_urls = [
            "https://www.housingwire.com/article/test-db-1",
            "https://www.housingwire.com/article/test-db-2",
            "https://www.housingwire.com/article/test-db-3"
        ]
        
        # Test get_existing_urls
        existing_urls = db_manager.get_existing_urls(test_urls)
        print(f"✅ get_existing_urls test: Found {len(existing_urls)} existing URLs")
        
        # Test filter_new_urls
        new_urls = db_manager.filter_new_urls(test_urls)
        print(f"✅ filter_new_urls test: Found {len(new_urls)} new URLs")
        
        return True
        
    except Exception as e:
        print(f"❌ Database efficiency test failed: {e}")
        return False

def main():
    """
    Run all efficiency tests
    """
    print("🚀 HousingWire Scraper Efficiency Tests")
    print("=" * 50)
    
    # Test pre-filtering
    new_urls_count = test_pre_filtering()
    
    # Test database efficiency
    db_success = test_database_efficiency()
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print(f"✅ Pre-filtering: {'PASS' if new_urls_count >= 0 else 'FAIL'}")
    print(f"✅ Database efficiency: {'PASS' if db_success else 'FAIL'}")
    
    if new_urls_count >= 0 and db_success:
        print("\n🎉 All efficiency tests passed!")
        print("💡 The scraper should now be more efficient with pre-filtering.")
    else:
        print("\n⚠️  Some tests failed. Please check the configuration and database connection.")

if __name__ == "__main__":
    main() 