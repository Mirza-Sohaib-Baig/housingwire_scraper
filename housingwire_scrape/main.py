from .categories import get_all_article_urls_from_sitemap, categorize_articles
from .article_scraper import scrape_articles_batch
from .storage import save_to_csv, save_by_category, load_existing_data, get_new_articles
from .config import Config
from .auth import HousingWireAuth
import os

def setup_authentication():
    """
    Set up authentication based on configuration
    """
    auth = HousingWireAuth()
    auth_method = Config.get_auth_method()
    
    if auth_method == "none":
        print("No authentication credentials found - proceeding without login")
        return auth
    
    print(f"Using authentication method: {auth_method}")
    
    if auth_method == "session_file" and Config.SESSION_FILE:
        # Try to load existing session
        if auth.load_session(Config.SESSION_FILE):
            print("Successfully loaded existing session")
            return auth
        else:
            print("Failed to load session, trying other methods...")
    
    if auth_method == "token_url" and Config.TOKEN_URL:
        # Login with token URL
        if auth.login_with_token(Config.TOKEN_URL):
            if Config.SESSION_FILE:
                auth.save_session(Config.SESSION_FILE)
            return auth
        else:
            print("Token URL authentication failed")
    
    elif auth_method == "email_token" and Config.EMAIL and Config.TOKEN:
        # Login with email and token
        if auth.login_with_email_token(Config.EMAIL, Config.TOKEN):
            if Config.SESSION_FILE:
                auth.save_session(Config.SESSION_FILE)
            return auth
        else:
            print("Email/token authentication failed")
    
    elif auth_method == "username_password":
        # Traditional username/password (if supported)
        print("Username/password authentication not yet implemented")
    
    print("Authentication failed, proceeding without login")
    return auth

def main():
    """
    Main function to orchestrate the HousingWire scraping process
    """
    # Load configuration
    Config.load_from_env()
    Config.load_from_file()
    
    print("Starting HousingWire scraper...")
    
    # Set up authentication
    auth = setup_authentication()
    
    # Step 1: Get all article URLs from sitemaps
    print("Fetching article URLs from sitemaps...")
    article_urls = get_all_article_urls_from_sitemap(Config.SITEMAP_INDEX_URL)
    print(f"Found {len(article_urls)} articles in sitemaps")
    
    if not article_urls:
        print("No articles found. Exiting.")
        return
    
    # Step 2: Load existing data to avoid re-scraping
    existing_articles = load_existing_data(Config.OUTPUT_FILENAME)
    
    # Step 3: Filter out already scraped articles
    new_articles = get_new_articles(existing_articles, article_urls)
    
    if not new_articles:
        print("No new articles to scrape. All articles are already in the CSV.")
        return
    
    # Step 4: Scrape the new articles (using authenticated session if available)
    print(f"Scraping {len(new_articles)} new articles...")
    scraped_articles = scrape_articles_batch(new_articles, int(Config.DELAY_BETWEEN_REQUESTS), Config.MAX_RETRIES)
    
    # Step 5: Combine with existing data
    all_articles = existing_articles + scraped_articles
    
    # Step 6: Save to CSV
    print("Saving articles to CSV...")
    save_to_csv(all_articles, Config.OUTPUT_FILENAME)
    
    # Step 7: Also save by category (optional)
    print("Saving articles by category...")
    articles_by_category = {}
    for article in scraped_articles:
        category = article.get('category', 'uncategorized')
        if category not in articles_by_category:
            articles_by_category[category] = []
        articles_by_category[category].append(article)
    
    save_by_category(articles_by_category, "housingwire_articles")
    
    # Step 8: Save updated session if authenticated
    if auth.is_authenticated and Config.SESSION_FILE:
        auth.save_session(Config.SESSION_FILE)
        print("Updated session saved")
    
    print("Scraping completed successfully!")
    print(f"Total articles in database: {len(all_articles)}")
    print(f"New articles scraped: {len(scraped_articles)}")

if __name__ == "__main__":
    main() 