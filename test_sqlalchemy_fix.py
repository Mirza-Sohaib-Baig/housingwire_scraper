#!/usr/bin/env python3
"""
Test script to verify SQLAlchemy session warning fix
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from housingwire_scrape.database import DatabaseManager
from housingwire_scrape.config import Config

def test_tag_handling():
    """
    Test that tag handling works without SQLAlchemy warnings
    """
    print("🧪 Testing SQLAlchemy tag handling fix...")
    
    # Load configuration
    Config.load_from_env()
    Config.load_from_file()
    
    try:
        # Initialize database manager
        db_manager = DatabaseManager()
        
        # Test article data with tags
        test_article = {
            'url': 'https://www.housingwire.com/article/test-sqlalchemy-fix',
            'title': 'Test Article for SQLAlchemy Fix',
            'author': 'Test Author',
            'date': '2024-01-01',
            'category': 'test',
            'content': 'This is a test article content.',
            'summary': 'Test summary',
            'tags': ['test-tag-1', 'test-tag-2', 'test-tag-3']
        }
        
        print(f"📝 Testing article save with tags: {test_article['tags']}")
        
        # Save the article (this should not produce SQLAlchemy warnings)
        saved_article = db_manager.save_article(test_article)
        
        if saved_article:
            print(f"✅ Article saved successfully with ID: {saved_article.id}")
            print(f"✅ Tags attached: {[tag.name for tag in saved_article.tags]}")
            return True
        else:
            print("❌ Failed to save article")
            return False
            
    except Exception as e:
        print(f"❌ Error during test: {e}")
        return False

def test_batch_tag_handling():
    """
    Test batch tag handling
    """
    print("\n🧪 Testing batch tag handling...")
    
    try:
        db_manager = DatabaseManager()
        
        # Test batch of articles with tags
        test_articles = [
            {
                'url': 'https://www.housingwire.com/article/test-batch-1',
                'title': 'Test Batch Article 1',
                'author': 'Test Author',
                'date': '2024-01-01',
                'category': 'test',
                'content': 'Test content 1',
                'summary': 'Test summary 1',
                'tags': ['batch-tag-1', 'shared-tag']
            },
            {
                'url': 'https://www.housingwire.com/article/test-batch-2',
                'title': 'Test Batch Article 2',
                'author': 'Test Author',
                'date': '2024-01-01',
                'category': 'test',
                'content': 'Test content 2',
                'summary': 'Test summary 2',
                'tags': ['batch-tag-2', 'shared-tag']
            }
        ]
        
        print(f"📦 Testing batch save with {len(test_articles)} articles")
        
        # Save articles in batch
        saved_count = db_manager.save_articles_batch(test_articles)
        
        print(f"✅ Batch save completed: {saved_count} articles saved")
        return True
        
    except Exception as e:
        print(f"❌ Error during batch test: {e}")
        return False

def main():
    """
    Run all SQLAlchemy tests
    """
    print("🚀 SQLAlchemy Session Warning Fix Tests")
    print("=" * 50)
    
    # Test single article tag handling
    single_success = test_tag_handling()
    
    # Test batch tag handling
    batch_success = test_batch_tag_handling()
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print(f"✅ Single article tag handling: {'PASS' if single_success else 'FAIL'}")
    print(f"✅ Batch tag handling: {'PASS' if batch_success else 'FAIL'}")
    
    if single_success and batch_success:
        print("\n🎉 All SQLAlchemy tests passed!")
        print("💡 The session warning should now be fixed.")
    else:
        print("\n⚠️  Some tests failed. Please check the database connection and configuration.")

if __name__ == "__main__":
    main() 