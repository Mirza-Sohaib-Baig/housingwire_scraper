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
        """
        session = self.get_session()
        try:
            # Check if article already exists
            existing_article = session.query(Article).filter(Article.url == article_data['url']).first()
            if existing_article:
                logger.info(f"Article already exists: {article_data['url']}")
                return existing_article
            
            # Create new article
            article = Article(
                url=article_data['url'],
                title=article_data.get('title', ''),
                author=article_data.get('author', ''),
                published_date=self._parse_date(article_data.get('date', '')),
                category=article_data.get('category', ''),
                content=article_data.get('content', ''),
                summary=article_data.get('summary', '')
            )
            
            # Handle tags
            if article_data.get('tags'):
                for tag_name in article_data['tags']:
                    tag = self._get_or_create_tag(session, tag_name)
                    article.tags.append(tag)
            
            session.add(article)
            session.commit()
            session.refresh(article)
            
            logger.info(f"Saved article: {article.title}")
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
        """
        saved_count = 0
        session = self.get_session()
        
        try:
            for article_data in articles_data:
                try:
                    # Check if article already exists
                    existing_article = session.query(Article).filter(Article.url == article_data['url']).first()
                    if existing_article:
                        continue
                    
                    # Create new article
                    article = Article(
                        url=article_data['url'],
                        title=article_data.get('title', ''),
                        author=article_data.get('author', ''),
                        published_date=self._parse_date(article_data.get('date', '')),
                        category=article_data.get('category', ''),
                        content=article_data.get('content', ''),
                        summary=article_data.get('summary', '')
                    )
                    
                    # Handle tags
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
            logger.info(f"Successfully saved {saved_count} new articles")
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
        tag = session.query(Tag).filter(Tag.name == tag_name).first()
        if not tag:
            tag = Tag(name=tag_name)
            session.add(tag)
            session.flush()  # Get the ID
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