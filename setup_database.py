#!/usr/bin/env python3
"""
Database setup script for HousingWire scraper
This script helps you set up PostgreSQL database and create tables
"""

import os
import sys
from housingwire_scrape.database import DatabaseManager
from housingwire_scrape.config import Config

def setup_database():
    """
    Set up the PostgreSQL database and create tables
    """
    print("="*60)
    print("HOUSINGWIRE SCRAPER - DATABASE SETUP")
    print("="*60)
    
    # Load configuration
    Config.load_from_env()
    Config.load_from_file()
    
    print("\nDatabase Configuration:")
    print(f"Host: {os.getenv('DB_HOST', 'localhost')}")
    print(f"Port: {os.getenv('DB_PORT', '5432')}")
    print(f"Database: {os.getenv('DB_NAME', 'housingwire_db')}")
    print(f"User: {os.getenv('DB_USER', 'postgres')}")
    print(f"Password: {'*' * len(os.getenv('DB_PASSWORD', ''))}")
    
    print("\nStep 1: Testing database connection...")
    
    try:
        # Test connection
        db_manager = DatabaseManager()
        print("✅ Database connection successful!")
        
        print("\nStep 2: Creating database tables...")
        db_manager.create_tables()
        print("✅ Database tables created successfully!")
        
        print("\nStep 3: Testing basic operations...")
        
        # Test basic operations
        session = db_manager.get_session()
        try:
            # Test query
            stats = db_manager.get_article_stats()
            print(f"✅ Database operations working! Current stats: {stats}")
        finally:
            db_manager.close_session(session)
        
        print("\n" + "="*60)
        print("🎉 DATABASE SETUP COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("\nYou can now run the scraper with:")
        print("python -m housingwire_scrape.main")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Database setup failed: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure PostgreSQL is running")
        print("2. Check your database credentials in .env file")
        print("3. Ensure the database exists")
        print("4. Verify network connectivity")
        
        print("\nExample .env file:")
        print("DB_HOST=localhost")
        print("DB_PORT=5432")
        print("DB_NAME=housingwire_db")
        print("DB_USER=postgres")
        print("DB_PASSWORD=your_password")
        
        return False

def create_database_script():
    """
    Generate SQL script to create the database
    """
    sql_script = """
-- PostgreSQL Database Setup Script for HousingWire Scraper
-- Run this script in pgAdmin or psql

-- Create database (run as superuser)
CREATE DATABASE housingwire_db;

-- Connect to the database
\\c housingwire_db;

-- Create user (optional - if you want a dedicated user)
-- CREATE USER housingwire_user WITH PASSWORD 'your_password';
-- GRANT ALL PRIVILEGES ON DATABASE housingwire_db TO housingwire_user;

-- The Python script will create all tables automatically
-- But here are the table structures for reference:

-- Articles table
CREATE TABLE IF NOT EXISTS articles (
    id SERIAL PRIMARY KEY,
    url VARCHAR(500) UNIQUE NOT NULL,
    title VARCHAR(500) NOT NULL,
    author VARCHAR(200),
    published_date DATE,
    category VARCHAR(100),
    content TEXT,
    summary TEXT,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_articles_url ON articles(url);
CREATE INDEX IF NOT EXISTS idx_articles_category ON articles(category);
CREATE INDEX IF NOT EXISTS idx_articles_published_date ON articles(published_date);

-- Tags table
CREATE TABLE IF NOT EXISTS tags (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_tags_name ON tags(name);

-- Article-Tags association table
CREATE TABLE IF NOT EXISTS article_tags (
    article_id INTEGER REFERENCES articles(id) ON DELETE CASCADE,
    tag_id INTEGER REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (article_id, tag_id)
);

-- Categories table
CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    slug VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_categories_slug ON categories(slug);

-- Grant permissions (if using dedicated user)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO housingwire_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO housingwire_user;
"""
    
    with open('setup_database.sql', 'w') as f:
        f.write(sql_script)
    
    print("✅ SQL script created: setup_database.sql")
    print("You can run this script in pgAdmin to create the database manually.")

if __name__ == "__main__":
    print("HousingWire Scraper Database Setup")
    print("Choose an option:")
    print("1. Setup database automatically (recommended)")
    print("2. Generate SQL script for manual setup")
    print("3. Both")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice in ['1', '3']:
        setup_database()
    
    if choice in ['2', '3']:
        create_database_script()
    
    if choice not in ['1', '2', '3']:
        print("Invalid choice. Running automatic setup...")
        setup_database() 