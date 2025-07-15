import requests
from bs4 import BeautifulSoup
import time
from urllib.parse import urlparse
import re
from .utils import create_session

def scrape_article(url, session=None, max_retries=3):
    """
    Scrape a single article and return its metadata and content with retry logic
    """
    if session is None:
        session = create_session()
    
    for attempt in range(max_retries):
        try:
            response = session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            article_data = {
                'url': url,
                'title': '',
                'author': '',
                'date': '',
                'category': '',
                'content': '',
                'summary': '',
                'tags': []
            }
            
            # Extract title
            title_elem = soup.find('h1', class_='entry-title') or soup.find('h1')
            if title_elem:
                article_data['title'] = title_elem.get_text(strip=True)
            
            # Extract author
            author_elem = soup.find('a', class_='author') or soup.find('span', class_='author')
            if author_elem:
                article_data['author'] = author_elem.get_text(strip=True)
            
            # Extract date
            date_elem = soup.find('time') or soup.find('span', class_='date')
            if date_elem:
                article_data['date'] = date_elem.get_text(strip=True)
            
            # Extract category from URL
            parsed_url = urlparse(url)
            path_parts = parsed_url.path.split('/')
            if 'category' in path_parts:
                cat_index = path_parts.index('category')
                if cat_index + 1 < len(path_parts):
                    article_data['category'] = path_parts[cat_index + 1]
            
            # Extract content
            content_elem = soup.find('div', class_='entry-content') or soup.find('article')
            if content_elem:
                # Remove script and style elements
                for script in content_elem(["script", "style"]):
                    script.decompose()
                
                article_data['content'] = content_elem.get_text(strip=True)
            
            # Extract summary (first paragraph or meta description)
            summary_elem = soup.find('meta', attrs={'name': 'description'})
            if summary_elem:
                article_data['summary'] = summary_elem.get('content', '')
            elif content_elem:
                # Get first paragraph as summary
                first_p = content_elem.find('p')
                if first_p:
                    article_data['summary'] = first_p.get_text(strip=True)
            
            # Extract tags
            tag_elems = soup.find_all('a', class_='tag') or soup.find_all('a', href=re.compile(r'/tag/'))
            article_data['tags'] = [tag.get_text(strip=True) for tag in tag_elems]
            
            return article_data
            
        except Exception as e:
            print(f"Attempt {attempt + 1} failed for article {url}: {e}")
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 2
                print(f"Waiting {wait_time} seconds before retry...")
                time.sleep(wait_time)
            else:
                print(f"Failed to scrape article {url} after {max_retries} attempts")
                return {
                    'url': url,
                    'title': '',
                    'author': '',
                    'date': '',
                    'category': '',
                    'content': '',
                    'summary': '',
                    'tags': [],
                    'error': str(e)
                }

def scrape_articles_batch(article_urls, delay=2, max_retries=3):
    """
    Scrape multiple articles with a delay between requests and retry logic
    """
    session = create_session()
    scraped_articles = []
    
    for i, article_data in enumerate(article_urls):
        url = article_data.get('url')
        if not url:
            continue
            
        print(f"Scraping article {i+1}/{len(article_urls)}: {url}")
        
        article = scrape_article(url, session, max_retries)
        scraped_articles.append(article)
        
        # Add delay to be respectful to the server
        if i < len(article_urls) - 1:  # Don't delay after the last request
            time.sleep(delay)
    
    return scraped_articles 