#!/usr/bin/env python3
"""
Cache management utility for HousingWire scraper
"""

import sys
import os
from housingwire_scrape.sitemap_cache import SitemapCache
from colorama import Fore, Style

def show_cache_stats():
    """Show cache statistics"""
    cache = SitemapCache()
    stats = cache.get_cache_stats()
    
    print(f"{Fore.CYAN}📋 Sitemap Cache Statistics")
    print(f"{Fore.CYAN}{'='*40}")
    
    if stats['total_urls'] > 0:
        print(f"{Fore.GREEN}✅ Cache exists")
        print(f"   Total URLs: {stats['total_urls']:,}")
        if stats['last_updated']:
            from datetime import datetime
            last_updated = datetime.fromisoformat(stats['last_updated'])
            print(f"   Last Updated: {last_updated.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Cache File: {stats['cache_file']}")
    else:
        print(f"{Fore.YELLOW}⚠️  No cache found")
    
    print()

def clear_cache():
    """Clear the sitemap cache"""
    cache = SitemapCache()
    
    if os.path.exists(cache.cache_file):
        try:
            os.remove(cache.cache_file)
            print(f"{Fore.GREEN}✅ Cache cleared successfully")
        except Exception as e:
            print(f"{Fore.RED}❌ Error clearing cache: {e}")
    else:
        print(f"{Fore.YELLOW}⚠️  No cache file found to clear")

def main():
    """Main function"""
    if len(sys.argv) < 2:
        print(f"{Fore.CYAN}Usage:")
        print(f"  python cache_manager.py stats    - Show cache statistics")
        print(f"  python cache_manager.py clear    - Clear the cache")
        print(f"  python cache_manager.py help     - Show this help")
        return
    
    command = sys.argv[1].lower()
    
    if command == "stats":
        show_cache_stats()
    elif command == "clear":
        clear_cache()
    elif command == "help":
        print(f"{Fore.CYAN}Cache Management Commands:")
        print(f"  stats    - Show cache statistics")
        print(f"  clear    - Clear the cache")
        print(f"  help     - Show this help")
    else:
        print(f"{Fore.RED}❌ Unknown command: {command}")
        print(f"Use 'python cache_manager.py help' for usage information")

if __name__ == "__main__":
    main() 