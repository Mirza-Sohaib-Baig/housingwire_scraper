import requests
from bs4 import BeautifulSoup, Tag
import time
from urllib.parse import urlparse
import re
from .utils import create_session
from tqdm import tqdm
from colorama import Fore, Back, Style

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
            if content_elem and isinstance(content_elem, Tag):
                # Remove script and style elements
                for script in content_elem.find_all(["script", "style"]):
                    script.decompose()
                
                article_data['content'] = content_elem.get_text(strip=True)
            
            # Extract summary (first paragraph or meta description)
            summary_elem = soup.find('meta', attrs={'name': 'description'})
            if summary_elem and isinstance(summary_elem, Tag):
                article_data['summary'] = summary_elem.get('content', '')
            elif content_elem and isinstance(content_elem, Tag):
                # Get first paragraph as summary
                first_p = content_elem.find('p')
                if first_p and isinstance(first_p, Tag):
                    article_data['summary'] = first_p.get_text(strip=True)
            
            # Extract tags
            tag_elems = soup.find_all('a', class_='tag') or soup.find_all('a', href=re.compile(r'/tag/'))
            article_data['tags'] = [tag.get_text(strip=True) for tag in tag_elems]
            return article_data
            
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 2
                time.sleep(wait_time)
            else:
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

def scrape_articles_batch(article_urls, delay=2, max_retries=3, session=None):
    """
    Scrape multiple articles with a delay between requests and retry logic with progress bars
    """
    if session is None:
        session = create_session()
    scraped_articles = []
    
    if not article_urls:
        print(f"{Fore.YELLOW}⚠️  No articles to scrape")
        return scraped_articles
    
    print(f"{Fore.CYAN}📰 Starting to scrape {len(article_urls)} articles...")
    print(f"{Fore.CYAN}⏱️  Delay between requests: {delay}s")
    
    # Create progress bar for article scraping
    with tqdm(total=len(article_urls), desc=f"{Fore.GREEN}Scraping Articles", 
              bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]') as pbar:
        
        for i, article_data in enumerate(article_urls):
            url = article_data.get('url')
            if not url:
                pbar.update(1)
                continue
            
            # Update progress bar description
            pbar.set_description(f"{Fore.GREEN}Scraping Article {i+1}/{len(article_urls)}")
            
            article = scrape_article(url, session, max_retries)
            scraped_articles.append(article)
            
            # Update progress bar with article info
            if article.get('title'):
                title_preview = article['title'][:30] + "..." if len(article['title']) > 30 else article['title']
                pbar.set_postfix({
                    'Title': title_preview,
                    'Category': article.get('category', 'N/A'),
                    'Status': f"{Fore.GREEN}✓" if not article.get('error') else f"{Fore.RED}✗"
                })
            else:
                pbar.set_postfix({
                    'Title': 'No title',
                    'Category': 'N/A',
                    'Status': f"{Fore.RED}✗"
                })
            
            pbar.update(1)
            
            # Add delay to be respectful to the server
            if i < len(article_urls) - 1:  # Don't delay after the last request
                time.sleep(delay)
    
    # Summary
    successful = len([a for a in scraped_articles if not a.get('error')])
    failed = len([a for a in scraped_articles if a.get('error')])
    
    print(f"\n{Fore.GREEN}✅ Scraping completed!")
    print(f"{Fore.GREEN}📊 Successfully scraped: {successful} articles")
    if failed > 0:
        print(f"{Fore.RED}❌ Failed to scrape: {failed} articles")
    
    return scraped_articles

def scrape_and_save_articles_realtime(article_urls, storage_manager, delay=2, max_retries=3, session=None):
    """
    Scrape articles and save them in real-time batches as soon as batch size is reached
    Note: This function assumes URLs have been pre-filtered to exclude already existing articles
    """
    if session is None:
        session = create_session()
    
    if not article_urls:
        print(f"{Fore.YELLOW}⚠️  No articles to scrape")
        return 0
    
    batch_size = storage_manager.batch_size
    current_batch = []
    total_saved = 0
    
    print(f"{Fore.CYAN}📰 Starting real-time scrape and save for {len(article_urls)} articles...")
    print(f"{Fore.CYAN}⏱️  Delay between requests: {delay}s")
    print(f"{Fore.CYAN}📦 Batch size: {batch_size}")
    
    # Create a single, persistent progress bar
    with tqdm(total=len(article_urls), desc=f"{Fore.GREEN}Scraping & Saving", 
              bar_format='{desc}: {percentage:3.0f}%|{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]',
              position=0, leave=True) as pbar:
        
        for i, article_data in enumerate(article_urls):
            url = article_data.get('url')
            if not url:
                pbar.update(1)
                continue
            
            # Update progress bar description
            pbar.set_description(f"{Fore.GREEN}Scraping Article {i+1}/{len(article_urls)}")
            
            # Scrape the article
            article = scrape_article(url, session, max_retries)
            current_batch.append(article)
            
            # Update progress bar with article info
            if article.get('title'):
                title_preview = article['title'][:25] + "..." if len(article['title']) > 25 else article['title']
                pbar.set_postfix({
                    'Title': title_preview,
                    'Batch': f"{len(current_batch)}/{batch_size}",
                    'Saved': total_saved,
                    'Status': f"{Fore.GREEN}✓" if not article.get('error') else f"{Fore.RED}✗"
                })
            else:
                pbar.set_postfix({
                    'Title': 'No title',
                    'Batch': f"{len(current_batch)}/{batch_size}",
                    'Saved': total_saved,
                    'Status': f"{Fore.RED}✗"
                })
            
            # Check if batch is full or if this is the last article
            if len(current_batch) >= batch_size or i == len(article_urls) - 1:
                # Show batch save message inline
                pbar.write(f"{Fore.CYAN}💾 Saving batch of {len(current_batch)} articles...")
                
                try:
                    # Save batch without showing internal progress bars
                    # Note: No need for duplicate checking here since URLs are pre-filtered
                    batch_saved = storage_manager._save_articles_batched_silent(current_batch)
                    total_saved += batch_saved
                    pbar.write(f"{Fore.GREEN}✅ Batch saved: {batch_saved} articles (Total: {total_saved})")
                except Exception as e:
                    pbar.write(f"{Fore.RED}❌ Batch save failed: {e}")
                
                # Clear the batch for next round
                current_batch = []
            
            pbar.update(1)
            
            # Add delay to be respectful to the server
            if i < len(article_urls) - 1:  # Don't delay after the last request
                time.sleep(delay)
    
    # Final summary
    successful = total_saved
    failed = len([a for a in article_urls if a.get('error')])
    
    print(f"\n{Fore.GREEN}✅ Real-time scraping and saving completed!")
    print(f"{Fore.GREEN}📊 Successfully saved: {successful} articles")
    if failed > 0:
        print(f"{Fore.RED}❌ Failed to scrape: {failed} articles")
    
    return total_saved 