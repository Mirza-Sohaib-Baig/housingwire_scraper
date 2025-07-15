import requests
import xml.etree.ElementTree as ET
from urllib.parse import urljoin
import time
import random

def create_session():
    """
    Create a requests session with proper headers to mimic a real browser
    """
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    })
    return session

def get_sitemap_urls(sitemap_index_url, session=None, max_retries=3):
    """
    Parse the sitemap index and return all sitemap URLs with retry logic
    """
    if session is None:
        session = create_session()
    
    for attempt in range(max_retries):
        try:
            response = session.get(sitemap_index_url, timeout=30)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            # Extract URLs from sitemap index
            sitemap_urls = []
            for sitemap in root.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}sitemap'):
                loc = sitemap.find('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
                if loc is not None:
                    sitemap_urls.append(loc.text)
            
            return sitemap_urls
            
        except Exception as e:
            print(f"Attempt {attempt + 1} failed for sitemap index: {e}")
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 5 + random.uniform(1, 3)
                print(f"Waiting {wait_time:.1f} seconds before retry...")
                time.sleep(wait_time)
            else:
                print(f"Failed to fetch sitemap index after {max_retries} attempts")
                return []

def get_urls_from_sitemap(sitemap_url, session=None, max_retries=3):
    """
    Parse a single sitemap and return all URLs with their metadata and retry logic
    """
    if session is None:
        session = create_session()
    
    for attempt in range(max_retries):
        try:
            response = session.get(sitemap_url, timeout=30)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            urls = []
            
            for url in root.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}url'):
                url_data = {}
                
                loc = url.find('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
                if loc is not None:
                    url_data['url'] = loc.text
                
                lastmod = url.find('{http://www.sitemaps.org/schemas/sitemap/0.9}lastmod')
                if lastmod is not None:
                    url_data['lastmod'] = lastmod.text
                
                urls.append(url_data)
            
            return urls
            
        except Exception as e:
            print(f"Attempt {attempt + 1} failed for sitemap {sitemap_url}: {e}")
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 5 + random.uniform(1, 3)
                print(f"Waiting {wait_time:.1f} seconds before retry...")
                time.sleep(wait_time)
            else:
                print(f"Failed to fetch sitemap {sitemap_url} after {max_retries} attempts")
                return []

def get_all_article_urls(sitemap_index_url, max_retries=3):
    """
    Get all article URLs from all post sitemaps with better error handling
    """
    session = create_session()
    sitemap_urls = get_sitemap_urls(sitemap_index_url, session, max_retries)
    if not sitemap_urls:
        return []
    post_sitemaps = [url for url in sitemap_urls if 'post-sitemap' in url]
    
    all_articles = []
    successful_sitemaps = 0
    
    for i, sitemap_url in enumerate(post_sitemaps):
        print(f"Processing sitemap {i+1}/{len(post_sitemaps)}: {sitemap_url}")
        articles = get_urls_from_sitemap(sitemap_url, session, max_retries)
        
        if articles:
            all_articles.extend(articles)
            successful_sitemaps += 1
            print(f"Successfully processed sitemap with {len(articles)} articles")
        else:
            print(f"Failed to process sitemap: {sitemap_url}")
        
        # Add longer delay between sitemaps
        if i < len(post_sitemaps) - 1:
            wait_time = 3 + random.uniform(1, 2)
            print(f"Waiting {wait_time:.1f} seconds before next sitemap...")
            time.sleep(wait_time)
    
    print(f"Successfully processed {successful_sitemaps}/{len(post_sitemaps)} sitemaps")
    return all_articles

def get_category_urls(sitemap_index_url, max_retries=3):
    """
    Get category URLs from the category sitemap with retry logic
    """
    session = create_session()
    sitemap_urls = get_sitemap_urls(sitemap_index_url, session, max_retries)
    if not sitemap_urls:
        return []
    category_sitemap = [url for url in sitemap_urls if 'category-sitemap' in url]
    
    if category_sitemap:
        return get_urls_from_sitemap(category_sitemap[0], session, max_retries)
    return [] 