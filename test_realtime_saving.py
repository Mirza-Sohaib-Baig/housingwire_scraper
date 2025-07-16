#!/usr/bin/env python3
"""
Test script to verify real-time saving functionality
"""

from housingwire_scrape.article_scraper import scrape_and_save_articles_realtime
from housingwire_scrape.storage import StorageManager
from housingwire_scrape.config import Config

def test_realtime_saving():
    """Test the real-time saving functionality with a small batch"""
    
    print("🧪 Testing Real-time Saving Functionality")
    print("=" * 50)
    
    # Load configuration
    Config.load_from_env()
    Config.load_from_file()
    
    # Create storage manager with small batch size for testing
    print(f"📦 Setting up storage with batch size: 3")
    storage = StorageManager(use_database=True, csv_fallback=False, batch_size=3)
    
    # Create test article URLs (just a few for testing)
    test_articles = [
        {'url': 'https://www.housingwire.com/articles/test-article-1/'},
        {'url': 'https://www.housingwire.com/articles/test-article-2/'},
        {'url': 'https://www.housingwire.com/articles/test-article-3/'},
        {'url': 'https://www.housingwire.com/articles/test-article-4/'},
        {'url': 'https://www.housingwire.com/articles/test-article-5/'},
    ]
    
    print(f"📰 Testing with {len(test_articles)} test articles")
    print(f"📦 Expected: 2 batches (3 + 2 articles)")
    
    # Test real-time scraping and saving
    try:
        saved_count = scrape_and_save_articles_realtime(
            test_articles, 
            storage, 
            delay=1,  # Fast delay for testing
            max_retries=1
        )
        
        print(f"\n✅ Test completed!")
        print(f"📊 Articles saved: {saved_count}")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_realtime_saving() 