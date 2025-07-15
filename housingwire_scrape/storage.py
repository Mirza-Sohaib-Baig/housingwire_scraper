import pandas as pd
import os
from datetime import datetime

def save_to_csv(data, filename):
    """
    Save scraped articles data to a CSV file
    """
    if not data:
        print("No data to save")
        return
    
    # Convert list of dictionaries to DataFrame
    df = pd.DataFrame(data)
    
    # Handle tags list by joining them with semicolons
    if 'tags' in df.columns:
        df['tags'] = df['tags'].apply(lambda x: '; '.join(x) if isinstance(x, list) else x)
    
    # Save to CSV
    df.to_csv(filename, index=False, encoding='utf-8')
    print(f"Saved {len(data)} articles to {filename}")

def save_by_category(articles_by_category, base_filename):
    """
    Save articles organized by category to separate CSV files
    """
    for category, articles in articles_by_category.items():
        if not articles:
            continue
            
        # Create filename for this category
        safe_category = category.replace('/', '_').replace('\\', '_')
        filename = f"{base_filename}_{safe_category}.csv"
        
        save_to_csv(articles, filename)

def save_with_timestamp(data, base_filename):
    """
    Save data with timestamp in filename
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{base_filename}_{timestamp}.csv"
    save_to_csv(data, filename)

def load_existing_data(filename):
    """
    Load existing CSV data to avoid re-scraping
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
    Filter out articles that already exist in the CSV
    """
    existing_urls = {article.get('url', '') for article in existing_articles}
    new_articles_filtered = [article for article in new_articles if article.get('url', '') not in existing_urls]
    
    print(f"Found {len(new_articles_filtered)} new articles out of {len(new_articles)} total")
    return new_articles_filtered 