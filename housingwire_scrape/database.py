import os
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Date, Boolean, ForeignKey, Table
from datetime import date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
from datetime import datetime
from typing import List, Optional, Dict, Any
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base = declarative_base()

# Association table for many-to-many relationship between articles and tags
article_tags = Table(
    'article_tags',
    Base.metadata,
    Column('article_id', Integer, ForeignKey('articles.id'), primary_key=True),
    Column('tag_id', Integer, ForeignKey('tags.id'), primary_key=True)
)

class Article(Base):
    """
    Main articles table
    """
    __tablename__ = 'articles'
    
    id = Column(Integer, primary_key=True)
    url = Column(String(500), unique=True, nullable=False, index=True)
    title = Column(String(500), nullable=False)
    author = Column(String(200))
    published_date = Column(Date)
    category = Column(String(100), index=True)
    content = Column(Text)
    summary = Column(Text)
    scraped_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    tags = relationship("Tag", secondary=article_tags, back_populates="articles")
    
    def __repr__(self):
        return f"<Article(id={self.id}, title='{self.title[:50]}...', category='{self.category}')>"

class Tag(Base):
    """
    Tags table for article categorization
    """
    __tablename__ = 'tags'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    articles = relationship("Article", secondary=article_tags, back_populates="tags")
    
    def __repr__(self):
        return f"<Tag(id={self.id}, name='{self.name}')>"

class Category(Base):
    """
    Categories table for better organization
    """
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    slug = Column(String(100), unique=True, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=func.now())
    
    def __repr__(self):
        return f"<Category(id={self.id}, name='{self.name}', slug='{self.slug}')>"

class DatabaseManager:
    """
    Database connection and operation manager
    """
    
    def __init__(self, connection_string: Optional[str] = None):
        if connection_string:
            self.connection_string = connection_string
        else:
            # Build connection string from environment variables
            self.connection_string = self._build_connection_string()
        
        self.engine = None
        self.SessionLocal = None
        self._setup_engine()
    
    def _build_connection_string(self) -> str:
        """
        Build PostgreSQL connection string from environment variables
        """
        host = os.getenv('DB_HOST', 'localhost')
        port = os.getenv('DB_PORT', '5432')
        database = os.getenv('DB_NAME', 'housingwire_db')
        username = os.getenv('DB_USER', 'postgres')
        password = os.getenv('DB_PASSWORD', '')
        
        return f"postgresql://{username}:{password}@{host}:{port}/{database}"
    
    def _setup_engine(self):
        """
        Set up SQLAlchemy engine and session factory
        """
        try:
            self.engine = create_engine(
                self.connection_string,
                echo=False,  # Set to True for SQL debugging
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True
            )
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            # logger.info("Database engine setup successful")
        except Exception as e:
            # logger.error(f"Failed to setup database engine: {e}")
            raise
    
    def create_tables(self):
        """
        Create all database tables
        """
        try:
            Base.metadata.create_all(bind=self.engine)
            # logger.info("Database tables created successfully")
        except Exception as e:
            # logger.error(f"Failed to create tables: {e}")
            raise
    
    def get_session(self):
        """
        Get a database session
        """
        if self.SessionLocal is None:
            raise Exception("Database session factory not initialized. Check database connection.")
        return self.SessionLocal()
    
    def close_session(self, session):
        """
        Close a database session
        """
        session.close()
    
    def article_exists(self, url: str) -> bool:
        """
        Check if an article already exists in the database
        """
        session = self.get_session()
        try:
            article = session.query(Article).filter(Article.url == url).first()
            return article is not None
        finally:
            self.close_session(session)
    
    def save_article(self, article_data: Dict[str, Any]) -> Optional[Article]:
        """
        Save a single article to the database
        Note: This method assumes URLs have been pre-filtered to exclude already existing articles
        """
        session = self.get_session()
        try:
            # Create new article (no need to check for duplicates since URLs are pre-filtered)
            article = Article(
                url=article_data['url'],
                title=article_data.get('title', ''),
                author=article_data.get('author', ''),
                published_date=self._parse_date(article_data.get('date', '')),
                category=article_data.get('category', ''),
                content=article_data.get('content', ''),
                summary=article_data.get('summary', '')
            )
            
            # Handle tags - ensure proper session management
            if article_data.get('tags'):
                for tag_name in article_data['tags']:
                    tag = self._get_or_create_tag(session, tag_name)
                    article.tags.append(tag)
            
            session.add(article)
            session.commit()
            session.refresh(article)
            
            # logger.info(f"Saved article: {article.title}")
            return article
            
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to save article {article_data.get('url', '')}: {e}")
            return None
        finally:
            self.close_session(session)
    
    def save_articles_batch(self, articles_data: List[Dict[str, Any]]) -> int:
        """
        Save multiple articles to the database
        Note: This method assumes URLs have been pre-filtered to exclude already existing articles
        """
        saved_count = 0
        session = self.get_session()
        
        try:
            for article_data in articles_data:
                try:
                    # Create new article (no need to check for duplicates since URLs are pre-filtered)
                    article = Article(
                        url=article_data['url'],
                        title=article_data.get('title', ''),
                        author=article_data.get('author', ''),
                        published_date=self._parse_date(article_data.get('date', '')),
                        category=article_data.get('category', ''),
                        content=article_data.get('content', ''),
                        summary=article_data.get('summary', '')
                    )
                    
                    # Handle tags - ensure proper session management
                    if article_data.get('tags'):
                        for tag_name in article_data['tags']:
                            tag = self._get_or_create_tag(session, tag_name)
                            article.tags.append(tag)
                    
                    session.add(article)
                    saved_count += 1
                    
                except Exception as e:
                    logger.error(f"Failed to save article {article_data.get('url', '')}: {e}")
                    continue
            
            session.commit()
            # logger.info(f"Successfully saved {saved_count} new articles")
            return saved_count
            
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to save articles batch: {e}")
            return 0
        finally:
            self.close_session(session)
    
    def _get_or_create_tag(self, session, tag_name: str) -> Tag:
        """
        Get existing tag or create new one
        """
        # First try to get from session (in case it was already added in this transaction)
        for obj in session:
            if isinstance(obj, Tag) and obj.name == tag_name:
                return obj
        
        # Then check database
        tag = session.query(Tag).filter(Tag.name == tag_name).first()
        if not tag:
            tag = Tag(name=tag_name)
            session.add(tag)
        return tag
    
    def _parse_date(self, date_string: str) -> Optional[date]:
        """
        Parse date string to Date object
        """
        if not date_string:
            return None
        
        try:
            # Try different date formats
            for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%B %d, %Y']:
                try:
                    return datetime.strptime(date_string, fmt).date()
                except ValueError:
                    continue
            return None
        except Exception:
            return None
    
    def get_articles_by_category(self, category: str, limit: int = 100) -> List[Article]:
        """
        Get articles by category
        """
        session = self.get_session()
        try:
            articles = session.query(Article).filter(
                Article.category == category,
                Article.is_active == True
            ).order_by(Article.published_date.desc()).limit(limit).all()
            return articles
        finally:
            self.close_session(session)
    
    def get_articles_by_date_range(self, start_date: str, end_date: str) -> List[Article]:
        """
        Get articles within a date range
        """
        session = self.get_session()
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            
            articles = session.query(Article).filter(
                Article.published_date >= start,
                Article.published_date <= end,
                Article.is_active == True
            ).order_by(Article.published_date.desc()).all()
            return articles
        finally:
            self.close_session(session)
    
    def get_article_stats(self) -> Dict[str, Any]:
        """
        Get database statistics
        """
        session = self.get_session()
        try:
            total_articles = session.query(Article).count()
            total_categories = session.query(Article.category).distinct().count()
            total_tags = session.query(Tag).count()
            
            # Get articles by category
            category_counts = session.query(
                Article.category, 
                func.count(Article.id)
            ).group_by(Article.category).all()
            
            return {
                'total_articles': total_articles,
                'total_categories': total_categories,
                'total_tags': total_tags,
                'articles_by_category': {cat: count for cat, count in category_counts}
            }
        finally:
            self.close_session(session)
    
    def get_existing_urls(self, urls: List[str]) -> set:
        """
        Efficiently check which URLs from a list already exist in the database
        Returns a set of URLs that already exist
        
        This method is optimized for large URL lists:
        - Uses a single database query with IN clause
        - Handles very large lists efficiently
        - Returns results as a set for fast lookups
        """
        if not urls:
            return set()
        
        session = self.get_session()
        try:
            # Query all existing URLs in one go using IN clause for maximum efficiency
            # This is much faster than checking URLs one by one
            existing_articles = session.query(Article.url).filter(Article.url.in_(urls)).all()
            existing_urls = {article[0] for article in existing_articles}
            return existing_urls
        except Exception as e:
            logger.error(f"Error checking existing URLs: {e}")
            return set()
        finally:
            self.close_session(session)
    
    def filter_new_urls(self, urls: List[str]) -> List[str]:
        """
        Filter out URLs that already exist in the database
        Returns a list of URLs that don't exist yet
        
        This method is highly optimized for large URL lists:
        - Uses a single database query with IN clause
        - Processes URLs in batches if the list is very large (>10,000 URLs)
        - Returns only URLs that need to be scraped
        """
        if not urls:
            return []
        
        # For very large URL lists, process in batches to avoid memory issues
        batch_size = 10000
        if len(urls) > batch_size:
            logger.info(f"Processing {len(urls)} URLs in batches of {batch_size}")
            new_urls = []
            for i in range(0, len(urls), batch_size):
                batch_urls = urls[i:i + batch_size]
                existing_urls = self.get_existing_urls(batch_urls)
                batch_new_urls = [url for url in batch_urls if url not in existing_urls]
                new_urls.extend(batch_new_urls)
        else:
            # For smaller lists, process all at once
            existing_urls = self.get_existing_urls(urls)
            new_urls = [url for url in urls if url not in existing_urls]
        
        logger.info(f"Filtered {len(new_urls)} new URLs out of {len(urls)} total URLs")
        return new_urls 