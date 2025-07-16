import pandas as pd
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from .database import DatabaseManager
from .config import Config
from tqdm import tqdm
from colorama import Fore, Back, Style

class StorageManager:
    """
    Unified storage manager for both CSV and database with batch processing
    """
    
    def __init__(self, use_database: bool = True, csv_fallback: bool = False, batch_size: Optional[int] = None):
        self.use_database = use_database
        self.csv_fallback = csv_fallback
        self.batch_size = batch_size or Config.DB_BATCH_SIZE
        self.db_manager = None
        
        if self.use_database:
            try:
                self.db_manager = DatabaseManager()
                self.db_manager.create_tables()
                print(f"{Fore.GREEN}✅ Database storage initialized successfully (batch size: {self.batch_size})")
            except Exception as e:
                print(f"{Fore.RED}❌ Database initialization failed: {e}")
                if self.csv_fallback:
                    print(f"{Fore.YELLOW}⚠️  Falling back to CSV storage")
                    self.use_database = False
                else:
                    raise
    
    def save_articles(self, articles_data: List[Dict[str, Any]], filename: str = "housingwire_articles.csv") -> int:
        """
        Save articles to database (primary) or CSV (fallback) with batch processing
        """
        if not articles_data:
            return 0
        
        total_saved = 0
        
        if self.use_database and self.db_manager:
            try:
                total_saved = self._save_articles_batched(articles_data)
                # Only show success message for non-silent calls
                if len(articles_data) > self.batch_size:
                    print(f"{Fore.GREEN}✅ Saved {total_saved} articles to database in batches")
            except Exception as e:
                print(f"{Fore.RED}❌ Database save failed: {e}")
                if self.csv_fallback:
                    print(f"{Fore.YELLOW}⚠️  Falling back to CSV storage")
                    total_saved = self._save_to_csv(articles_data, filename)
                else:
                    print(f"{Fore.RED}❌ No CSV fallback enabled, save failed")
        else:
            total_saved = self._save_to_csv(articles_data, filename)
        
        return total_saved
    
    def _save_articles_batched_silent(self, articles_data: List[Dict[str, Any]]) -> int:
        """
        Save articles in configurable batches without progress bars (for use with main progress bar)
        """
        total_articles = len(articles_data)
        total_saved = 0
        
        # Calculate total batches
        total_batches = (total_articles + self.batch_size - 1) // self.batch_size
        
        for i in range(0, total_articles, self.batch_size):
            batch = articles_data[i:i + self.batch_size]
            
            try:
                if self.db_manager:
                    saved_in_batch = self.db_manager.save_articles_batch(batch)
                    total_saved += saved_in_batch
                    
            except Exception as e:
                print(f"{Fore.RED}🔍 DEBUG: Batch failed with error: {e}")
                # Continue with next batch instead of failing completely
        
        return total_saved

    def _save_articles_batched(self, articles_data: List[Dict[str, Any]]) -> int:
        """
        Save articles in configurable batches with progress tracking
        """
        total_articles = len(articles_data)
        total_saved = 0
        
        # Only show batch processing message for large batches
        if total_articles > self.batch_size:
            print(f"{Fore.CYAN}💾 Processing {total_articles:,} articles in batches of {self.batch_size}")
        
        # Calculate total batches
        total_batches = (total_articles + self.batch_size - 1) // self.batch_size
        
        # Create progress bar for batch processing
        with tqdm(total=total_batches, desc=f"{Fore.BLUE}Processing Batches", 
                  bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]',
                  position=1, leave=False) as pbar:
            
            for i in range(0, total_articles, self.batch_size):
                batch = articles_data[i:i + self.batch_size]
                batch_num = (i // self.batch_size) + 1
                
                # Update progress bar description
                pbar.set_description(f"{Fore.BLUE}Processing Batch {batch_num}/{total_batches}")
                
                try:
                    if self.db_manager:
                        saved_in_batch = self.db_manager.save_articles_batch(batch)
                        total_saved += saved_in_batch
                        
                        # Update progress bar with batch info
                        pbar.set_postfix({
                            'Batch Size': len(batch),
                            'Saved': saved_in_batch,
                            'Total Saved': total_saved,
                            'Status': f"{Fore.GREEN}✓"
                        })
                        
                except Exception as e:
                    pbar.set_postfix({
                        'Batch Size': len(batch),
                        'Saved': 0,
                        'Total Saved': total_saved,
                        'Status': f"{Fore.RED}✗"
                    })
                    print(f"{Fore.RED}❌ Batch {batch_num} failed: {e}")
                    # Continue with next batch instead of failing completely
                
                pbar.update(1)
        
        return total_saved
    
    def _save_to_csv(self, data: List[Dict[str, Any]], filename: str) -> int:
        """
        Save data to CSV file (fallback method)
        """
        if not data:
            return 0
        
        print(f"{Fore.CYAN}🔍 DEBUG: Saving to CSV file: {filename}")
        print(f"{Fore.CYAN}🔍 DEBUG: CSV data count: {len(data)}")
        
        try:
            # Convert list of dictionaries to DataFrame
            df = pd.DataFrame(data)
            
            # Handle tags list by joining them with semicolons
            if 'tags' in df.columns:
                df['tags'] = df['tags'].apply(lambda x: '; '.join(x) if isinstance(x, list) else x)
            
            # Save to CSV
            df.to_csv(filename, index=False, encoding='utf-8')
            print(f"{Fore.GREEN}✅ Saved {len(data)} articles to {filename}")
            print(f"{Fore.CYAN}🔍 DEBUG: CSV file created successfully")
            return len(data)
            
        except Exception as e:
            print(f"{Fore.RED}🔍 DEBUG: CSV save failed with error: {e}")
            print(f"{Fore.RED}❌ Error saving to CSV: {e}")
            return 0
    
    def save_by_category(self, articles_by_category: Dict[str, List[Dict[str, Any]]], base_filename: str = "housingwire_articles") -> int:
        """
        Save articles organized by category with batch processing
        """
        total_saved = 0
        
        if self.use_database and self.db_manager:
            # Database handles categories automatically with batching
            print(f"{Fore.CYAN}📂 Processing articles by category...")
            
            for category, articles in articles_by_category.items():
                if articles:
                    print(f"{Fore.CYAN}📁 Processing category '{category}' ({len(articles)} articles)...")
                    saved = self._save_articles_batched(articles)
                    total_saved += saved
                    print(f"{Fore.GREEN}✅ Saved {saved} articles in category '{category}' to database")
        else:
            # CSV fallback
            for category, articles in articles_by_category.items():
                if articles:
                    safe_category = category.replace('/', '_').replace('\\', '_')
                    filename = f"{base_filename}_{safe_category}.csv"
                    saved = self._save_to_csv(articles, filename)
                    total_saved += saved
        
        return total_saved
    
    def get_article_stats(self) -> Dict[str, Any]:
        """
        Get storage statistics
        """
        if self.use_database and self.db_manager:
            return self.db_manager.get_article_stats()
        else:
            # CSV stats
            csv_files = [f for f in os.listdir('.') if f.startswith('housingwire_articles') and f.endswith('.csv')]
            total_articles = 0
            
            for csv_file in csv_files:
                try:
                    df = pd.read_csv(csv_file)
                    total_articles += len(df)
                except:
                    continue
            
            return {
                'total_articles': total_articles,
                'storage_type': 'CSV',
                'files': csv_files
            }
    
    def article_exists(self, url: str) -> bool:
        """
        Check if article already exists
        """
        if self.use_database and self.db_manager:
            return self.db_manager.article_exists(url)
        else:
            # Check CSV files
            csv_files = [f for f in os.listdir('.') if f.startswith('housingwire_articles') and f.endswith('.csv')]
            
            for csv_file in csv_files:
                try:
                    df = pd.read_csv(csv_file)
                    if 'url' in df.columns and url in df['url'].values:
                        return True
                except:
                    continue
            
            return False
    
    def get_new_articles(self, existing_articles: List[Dict[str, Any]], new_articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter out articles that already exist
        """
        if self.use_database and self.db_manager:
            # Database handles this automatically in save_articles_batch
            return new_articles
        else:
            # CSV fallback
            existing_urls = {article.get('url', '') for article in existing_articles}
            new_articles_filtered = [article for article in new_articles if article.get('url', '') not in existing_urls]
            
            print(f"{Fore.CYAN}📊 Found {len(new_articles_filtered)} new articles out of {len(new_articles)} total")
            return new_articles_filtered

# Legacy functions for backward compatibility
def save_to_csv(data, filename):
    """
    Legacy function - use StorageManager instead
    """
    storage = StorageManager(use_database=False)
    return storage._save_to_csv(data, filename)

def save_by_category(articles_by_category, base_filename):
    """
    Legacy function - use StorageManager instead
    """
    storage = StorageManager(use_database=False)
    return storage.save_by_category(articles_by_category, base_filename)

def save_with_timestamp(data, base_filename):
    """
    Legacy function - use StorageManager instead
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{base_filename}_{timestamp}.csv"
    storage = StorageManager(use_database=False)
    return storage._save_to_csv(data, filename)

def load_existing_data(filename):
    """
    Legacy function - use StorageManager instead
    """
    if os.path.exists(filename):
        try:
            df = pd.read_csv(filename)
            return df.to_dict('records')
        except Exception as e:
            print(f"Error loading existing data: {e}")
    return []

def get_new_articles(existing_articles, new_articles):
    """
    Legacy function - use StorageManager instead
    """
    storage = StorageManager(use_database=False)
    return storage.get_new_articles(existing_articles, new_articles) 