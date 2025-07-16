from .categories import get_all_article_urls_from_sitemap, categorize_articles
from .article_scraper import scrape_articles_batch, scrape_and_save_articles_realtime
from .storage import StorageManager
from .config import Config
from .auth import HousingWireAuth
from .sitemap_cache import get_article_urls_with_cache
from colorama import Fore, Back, Style
import os

def setup_authentication():
    """
    Set up authentication based on configuration
    """
    auth = HousingWireAuth()
    auth_method = Config.get_auth_method()
    
    if auth_method == "none":
        print(f"{Fore.YELLOW}⚠️  No authentication credentials found - proceeding without login")
        return auth
    
    print(f"{Fore.CYAN}🔐 Using authentication method: {auth_method}")
    print(f"{Fore.CYAN}📋 Authentication priority: session_file > token_url > email_token > username_password > none")
    
    if auth_method == "session_file" and Config.SESSION_FILE:
        # Try to load existing session first (highest priority)
        print(f"{Fore.CYAN}📁 Attempting to load existing session from: {Config.SESSION_FILE}")
        if auth.load_session(Config.SESSION_FILE):
            print(f"{Fore.GREEN}✅ Successfully loaded and validated existing session")
            return auth
        else:
            print(f"{Fore.YELLOW}⚠️  Failed to load session, trying other methods...")
    
    if auth_method == "token_url" and Config.TOKEN_URL:
        # Login with token URL
        print(f"{Fore.CYAN}🔗 Attempting token URL authentication...")
        if auth.login_with_token(Config.TOKEN_URL):
            if Config.SESSION_FILE:
                auth.save_session(Config.SESSION_FILE)
                print(f"{Fore.GREEN}✅ Token authentication successful, session saved")
            return auth
        else:
            print(f"{Fore.RED}❌ Token URL authentication failed")
    
    elif auth_method == "email_token" and Config.EMAIL and Config.TOKEN:
        # Login with email and token
        print(f"{Fore.CYAN}📧 Attempting email/token authentication...")
        if auth.login_with_email_token(Config.EMAIL, Config.TOKEN):
            if Config.SESSION_FILE:
                auth.save_session(Config.SESSION_FILE)
                print(f"{Fore.GREEN}✅ Email/token authentication successful, session saved")
            return auth
        else:
            print(f"{Fore.RED}❌ Email/token authentication failed")
    
    elif auth_method == "username_password":
        # Traditional username/password (if supported)
        print(f"{Fore.YELLOW}⚠️  Username/password authentication not yet implemented")
    
    print(f"{Fore.YELLOW}⚠️  Authentication failed, proceeding without login")
    return auth

def main(force_refresh_sitemap: bool = False):
    """
    Main function to orchestrate the HousingWire scraping process
    
    Args:
        force_refresh_sitemap: If True, force refresh the sitemap cache
    """
    # Load configuration
    Config.load_from_env()
    Config.load_from_file()
    
    print(f"{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}🏠 HOUSINGWIRE SCRAPER STARTING")
    print(f"{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}⚙️  Configuration: Batch size = {Config.DB_BATCH_SIZE}, Delay = {Config.DELAY_BETWEEN_REQUESTS}s")
    
    # Set up authentication
    auth = setup_authentication()
    
    # Set up storage (database with CSV fallback and batch processing)
    print(f"{Fore.CYAN}🔍 DEBUG: Initializing storage manager...")
    print(f"{Fore.CYAN}🔍 DEBUG: Batch size from config: {Config.DB_BATCH_SIZE}")
    storage = StorageManager(use_database=True, csv_fallback=False, batch_size=Config.DB_BATCH_SIZE)
    print(f"{Fore.CYAN}🔍 DEBUG: Storage manager initialized")
    
    # Step 1: Get all article URLs from sitemaps (using cache if available)
    print(f"\n{Fore.CYAN}🔍 Step 1: Fetching article URLs from sitemaps...")
    if force_refresh_sitemap:
        print(f"{Fore.YELLOW}🔄 Force refreshing sitemap cache...")
    # Use cached sitemap data if available
    article_urls = get_article_urls_with_cache(Config.SITEMAP_INDEX_URL, force_refresh=force_refresh_sitemap)
    
    if not article_urls:
        print(f"{Fore.RED}❌ No articles found. Exiting.")
        return
    
    # Step 2: Filter out already scraped articles
    print(f"\n{Fore.CYAN}🔍 Step 2: Checking for existing articles...")
    if storage.use_database:
        # Database handles duplicate checking automatically
        new_articles = article_urls
        print(f"{Fore.CYAN}💾 Database mode: will check for duplicates during save")
    else:
        # CSV fallback - load existing data
        existing_articles = []
        csv_files = [f for f in os.listdir('.') if f.startswith('housingwire_articles') and f.endswith('.csv')]
        for csv_file in csv_files:
            try:
                import pandas as pd
                df = pd.read_csv(csv_file)
                existing_articles.extend(df.to_dict('records'))
            except:
                continue
        
        new_articles = storage.get_new_articles(existing_articles, article_urls)
    
    if not new_articles:
        print(f"{Fore.GREEN}✅ No new articles to scrape. All articles are already in storage.")
        return
    
    # Step 3: Scrape and save articles in real-time batches (using authenticated session if available)
    print(f"\n{Fore.CYAN}📰 Step 3: Scraping and saving {len(new_articles)} new articles in real-time batches...")
    # Pass the authenticated session to the scraper
    authenticated_session = auth.session if auth.is_authenticated else None
    saved_count = scrape_and_save_articles_realtime(new_articles, storage, int(Config.DELAY_BETWEEN_REQUESTS), Config.MAX_RETRIES, authenticated_session)
    print(f"{Fore.CYAN}🔍 DEBUG: Real-time save operation completed, saved {saved_count} articles")
    
    # Step 5: Category saving is now handled automatically during real-time saving
    print(f"\n{Fore.CYAN}📂 Step 5: Category saving completed during real-time processing")
    category_saved = saved_count  # Categories are saved as part of the real-time process
    
    # Step 6: Save updated session if authenticated
    if auth.is_authenticated and Config.SESSION_FILE:
        auth.save_session(Config.SESSION_FILE)
        print(f"{Fore.GREEN}✅ Updated session saved")
    
    # Step 7: Display beautiful statistics
    stats = storage.get_article_stats()
    
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.GREEN}🎉 SCRAPING COMPLETED SUCCESSFULLY!")
    print(f"{Fore.CYAN}{'='*60}")
    
    print(f"{Fore.CYAN}📊 SUMMARY:")
    print(f"  {Fore.WHITE}Storage Type: {Fore.CYAN}{stats.get('storage_type', 'Database')}")
    print(f"  {Fore.WHITE}Batch Size Used: {Fore.CYAN}{Config.DB_BATCH_SIZE}")
    print(f"  {Fore.WHITE}Total Articles in Database: {Fore.CYAN}{stats.get('total_articles', 0):,}")
    print(f"  {Fore.WHITE}New Articles Scraped: {Fore.GREEN}{saved_count:,}")
    print(f"  {Fore.WHITE}Articles Saved by Category: {Fore.GREEN}{category_saved:,}")
    
    if 'articles_by_category' in stats:
        print(f"\n{Fore.CYAN}📂 ARTICLES BY CATEGORY:")
        for category, count in stats['articles_by_category'].items():
            print(f"  {Fore.WHITE}{category}: {Fore.CYAN}{count:,}")
    
    print(f"\n{Fore.GREEN}✅ All done! Your HousingWire articles are now in the database.")
    print(f"{Fore.CYAN}{'='*60}")

if __name__ == "__main__":
    import sys
    
    # Check for command line arguments
    force_refresh = "--force-refresh" in sys.argv or "-f" in sys.argv
    
    if force_refresh:
        print(f"{Fore.YELLOW}🔄 Force refresh mode enabled")
    
    main(force_refresh_sitemap=force_refresh) 