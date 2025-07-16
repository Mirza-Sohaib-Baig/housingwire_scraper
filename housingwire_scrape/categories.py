from .utils import get_category_urls, get_all_article_urls

def get_category_urls_from_sitemap(sitemap_index_url):
    """
    Get all category URLs from the sitemap
    """
    return get_category_urls(sitemap_index_url)

def get_all_article_urls_from_sitemap(sitemap_index_url, session=None):
    """
    Get all article URLs from all post sitemaps
    """
    return get_all_article_urls(sitemap_index_url, session)

def categorize_articles(articles, categories):
    """
    Categorize articles based on their URLs and category information
    """
    categorized_articles = {}
    
    for article in articles:
        url = article.get('url', '')
        # Extract category from URL path
        # Example: https://www.housingwire.com/category/mortgage/article-title
        category = 'uncategorized'
        
        for cat in categories:
            cat_url = cat.get('url', '')
            if cat_url in url:
                category = cat_url.split('/')[-1]  # Get category name from URL
                break
        
        if category not in categorized_articles:
            categorized_articles[category] = []
        
        categorized_articles[category].append(article)
    
    return categorized_articles 