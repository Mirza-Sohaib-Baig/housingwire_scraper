import os
import json
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from .utils import get_all_article_urls
from .config import Config

class SitemapCache:
    """
    Cache sitemap URLs to avoid re-fetching all URLs on every run
    """
    
    def __init__(self, cache_file: str = "sitemap_cache.json"):
        self.cache_file = cache_file
        self.cache_data = self._load_cache()
    
    def _load_cache(self) -> Dict[str, Any]:
        """Load cache from file"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Warning: Could not load sitemap cache: {e}")
        return {
            'last_updated': None,
            'urls': [],
            'sitemap_hash': None,
            'total_urls': 0
        }
    
    def _save_cache(self):
        """Save cache to file"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache_data, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save sitemap cache: {e}")
    
    def _get_sitemap_hash(self, sitemap_index_url: str) -> str:
        """Generate hash of sitemap index to detect changes"""
        try:
            import requests
            response = requests.head(sitemap_index_url, timeout=30)
            # Use last-modified header if available, otherwise use current time
            last_modified = response.headers.get('last-modified', '')
            etag = response.headers.get('etag', '')
            content_length = response.headers.get('content-length', '')
            
            # Combine multiple headers for better change detection
            hash_string = f"{sitemap_index_url}:{last_modified}:{etag}:{content_length}"
            return hashlib.md5(hash_string.encode()).hexdigest()
        except:
            # Fallback to current time if we can't get headers
            return hashlib.md5(f"{sitemap_index_url}:{datetime.now().isoformat()}".encode()).hexdigest()
    
    def get_cached_urls(self) -> List[Dict[str, Any]]:
        """Get cached URLs if they exist and are recent"""
        if not self.cache_data['urls']:
            return []
        
        # Check if cache is recent (within 24 hours)
        if self.cache_data['last_updated']:
            try:
                last_updated = datetime.fromisoformat(self.cache_data['last_updated'])
                if datetime.now() - last_updated < timedelta(hours=24):
                    print(f"📋 Using cached sitemap URLs (last updated: {last_updated.strftime('%Y-%m-%d %H:%M')})")
                    return self.cache_data['urls']
            except:
                pass
        
        return []
    
    def update_cache(self, urls: List[Dict[str, Any]], sitemap_index_url: str):
        """Update cache with new URLs"""
        self.cache_data['urls'] = urls
        self.cache_data['last_updated'] = datetime.now().isoformat()
        self.cache_data['sitemap_hash'] = self._get_sitemap_hash(sitemap_index_url)
        self.cache_data['total_urls'] = len(urls)
        self._save_cache()
        print(f"📋 Updated sitemap cache with {len(urls)} URLs")
    
    def is_cache_valid(self, sitemap_index_url: str, max_age_hours: int = 24) -> bool:
        """Check if cache is valid and up-to-date"""
        if not self.cache_data['urls']:
            return False
        
        # Check if sitemap has changed
        current_hash = self._get_sitemap_hash(sitemap_index_url)
        if self.cache_data['sitemap_hash'] != current_hash:
            print(f"📋 Sitemap has changed, cache invalid")
            return False
        
        # Check if cache is recent (within specified hours)
        if self.cache_data['last_updated']:
            try:
                last_updated = datetime.fromisoformat(self.cache_data['last_updated'])
                age = datetime.now() - last_updated
                if age > timedelta(hours=max_age_hours):
                    print(f"📋 Cache is {age.total_seconds() / 3600:.1f} hours old, refreshing")
                    return False
                return True
            except:
                pass
        
        return False
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return {
            'total_urls': self.cache_data.get('total_urls', 0),
            'last_updated': self.cache_data.get('last_updated'),
            'cache_file': self.cache_file
        }

def get_article_urls_with_cache(sitemap_index_url: str, force_refresh: bool = False, max_age_hours: int = None) -> List[Dict[str, Any]]:
    """
    Get article URLs using cache if available, otherwise fetch from sitemap
    """
    cache = SitemapCache()
    
    # Use configurable max age if not specified
    if max_age_hours is None:
        from .config import Config
        max_age_hours = Config.SITEMAP_CACHE_MAX_AGE
    
    # Check if we should use cache
    if not force_refresh and cache.is_cache_valid(sitemap_index_url, max_age_hours):
        cached_urls = cache.get_cached_urls()
        if cached_urls:
            print(f"📋 Using cached sitemap data: {len(cached_urls)} URLs")
            return cached_urls
    
    # Fetch fresh data from sitemap
    print(f"📋 Fetching fresh sitemap data...")
    urls = get_all_article_urls(sitemap_index_url)
    
    # Update cache
    if urls:
        cache.update_cache(urls, sitemap_index_url)
    
    return urls 