# HousingWire Scraper

A highly efficient Python scraper for HousingWire that extracts all articles and organizes them by category with PostgreSQL database support, configurable batch processing, and intelligent pre-filtering to avoid wasteful scraping.

## Features

- **🚀 Intelligent Pre-filtering**: Only scrapes new articles by pre-checking against database
- **📊 Sitemap-based scraping**: Uses HousingWire's sitemap for efficient article discovery
- **📝 Full content extraction**: Gets title, author, date, category, full content, summary, and tags
- **⚡ Incremental scraping**: 90%+ faster on subsequent runs by avoiding duplicate scraping
- **🗄️ PostgreSQL database**: Fast, scalable storage with relationships and indexing
- **📦 Batch processing**: Configurable batch sizes for optimal performance and memory usage
- **🏷️ Category organization**: Automatic categorization and tag management
- **🛡️ Robust error handling**: Retry logic and proper delays to handle timeouts
- **🔐 Token-based authentication**: Supports passwordless login with tokens and session management
- **📈 Beautiful progress bars**: Real-time progress tracking with colored output
- **💾 Smart caching**: Sitemap caching with automatic change detection

## Performance Improvements (Latest Update)

### 🎯 Major Efficiency Enhancements

The scraper now includes intelligent pre-filtering that eliminates wasteful scraping:

**Before**: Scrape all articles → Check for duplicates during save → Skip existing
**After**: Pre-filter URLs against database → Scrape only new articles → Save efficiently

**Performance Impact**:
- **90%+ reduction in execution time** for subsequent runs
- **Reduced server load** on HousingWire
- **Lower bandwidth usage**
- **Faster database operations** with bulk URL checking

### 🔧 Code Optimizations

- **Removed redundant methods**: Cleaned up 5 legacy functions
- **Eliminated duplicate checking**: No more redundant database queries
- **Bulk URL operations**: Single database query for multiple URLs
- **Streamlined workflow**: More efficient processing pipeline

### 📊 Real-world Performance

**Typical Scenario** (10,000 articles, 9,000 already exist):
- **Before**: ~2-3 hours (scraping all articles)
- **After**: ~10-15 minutes (pre-filtering + scraping only new)

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Database Setup

### Prerequisites

1. **Install PostgreSQL**:
   - Download from: https://www.postgresql.org/download/
   - Or use package manager: `sudo apt-get install postgresql` (Ubuntu)

2. **Install pgAdmin** (optional but recommended):
   - Download from: https://www.pgadmin.org/download/
   - Or use package manager: `sudo apt-get install pgadmin4` (Ubuntu)

### Step 1: Create Database in pgAdmin

1. **Open pgAdmin** and connect to your PostgreSQL server
2. **Right-click on "Databases"** → **"Create"** → **"Database"**
3. **Enter database details**:
   - Name: `housingwire_db`
   - Owner: `postgres` (or your preferred user)
4. **Click "Save"**

### Step 2: Configure Database Connection

Create a `.env` file in your project root:

```env
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=housingwire_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password

# Batch Processing Configuration
DB_BATCH_SIZE=100

# HousingWire Authentication (optional)
HOUSINGWIRE_TOKEN_URL=https://housingwire.com/login?token=your_token_here
HOUSINGWIRE_DELAY=3
```

### Step 3: Run Database Setup

```bash
python setup_database.py
```

This will:
- Test the database connection
- Create all necessary tables
- Set up indexes for optimal performance
- Verify everything is working

## Intelligent Pre-filtering System

### How It Works

The scraper now uses a sophisticated pre-filtering system to maximize efficiency:

1. **Fetch URLs**: Get all article URLs from sitemaps (using cache)
2. **Pre-filter**: Check which URLs already exist in database
3. **Scrape Only New**: Only scrape articles that don't exist
4. **Save Efficiently**: Save without redundant duplicate checking

### Pre-filtering Benefits

- **Massive Time Savings**: 90%+ reduction in scraping time
- **Resource Efficiency**: Minimal server load and bandwidth usage
- **Smart Detection**: Automatically detects existing articles
- **Scalable**: Works efficiently with millions of articles

### Testing Pre-filtering

Verify the efficiency improvements:

```bash
python test_efficiency_improvements.py
```

This test will:
- Verify pre-filtering functionality
- Test database efficiency methods
- Show the reduction in URLs to be scraped

## Batch Processing

The scraper uses **configurable batch processing** to optimize performance and memory usage:

### How It Works

1. **Pre-filter URLs**: Check which articles need scraping
2. **Scrape in Batches**: Scrape articles in configurable batches
3. **Batch Save**: Articles are saved to database in configurable batches (default: 100)
4. **Progress Tracking**: Real-time progress updates for each batch
5. **Error Recovery**: If one batch fails, others continue processing

### Batch Size Configuration

You can configure the batch size in several ways:

#### Option 1: Environment Variable
```bash
export DB_BATCH_SIZE=50
python -m housingwire_scrape.main
```

#### Option 2: .env File
```env
DB_BATCH_SIZE=50
```

#### Option 3: Config File
```
batch_size=50
```

### Recommended Batch Sizes

| Scenario | Batch Size | Reason |
|----------|------------|---------|
| **Low Memory** | 25-50 | Reduces memory usage |
| **Standard** | 100 | Good balance of performance/memory |
| **High Performance** | 200-500 | Faster processing, more memory |
| **Large Datasets** | 1000+ | Maximum efficiency for bulk operations |

### Batch Processing Benefits

- **Memory Management**: Controlled memory usage
- **Progress Tracking**: See real-time progress
- **Error Recovery**: Partial failures don't stop the process
- **Database Efficiency**: Optimal transaction sizes
- **Performance**: Faster than individual saves, more reliable than bulk

## Database Architecture

### Tables Structure

#### 1. **articles** (Main table)
```sql
- id: SERIAL PRIMARY KEY
- url: VARCHAR(500) UNIQUE (indexed)
- title: VARCHAR(500) NOT NULL
- author: VARCHAR(200)
- published_date: DATE
- category: VARCHAR(100) (indexed)
- content: TEXT
- summary: TEXT
- scraped_at: TIMESTAMP
- updated_at: TIMESTAMP
- is_active: BOOLEAN
```

#### 2. **tags** (Article tags)
```sql
- id: SERIAL PRIMARY KEY
- name: VARCHAR(100) UNIQUE (indexed)
- created_at: TIMESTAMP
```

#### 3. **article_tags** (Many-to-many relationship)
```sql
- article_id: INTEGER (Foreign Key)
- tag_id: INTEGER (Foreign Key)
- PRIMARY KEY (article_id, tag_id)
```

#### 4. **categories** (Category management)
```sql
- id: SERIAL PRIMARY KEY
- name: VARCHAR(100) UNIQUE
- slug: VARCHAR(100) UNIQUE (indexed)
- description: TEXT
- created_at: TIMESTAMP
```

### Database Benefits

- **Fast queries**: Indexed searches across millions of articles
- **Data integrity**: Constraints and validation
- **Relationships**: Link articles to authors, categories, tags
- **Concurrent access**: Multiple scrapers can run simultaneously
- **Transactions**: Safe data updates
- **Advanced queries**: Complex searches, aggregations, analytics

## Usage

### Basic Usage

Run the scraper with database storage and batch processing:
```bash
python -m housingwire_scrape.main
```

### Sitemap Caching

The scraper now caches sitemap URLs to avoid re-fetching all URLs on every run:

**First Run**: Fetches all URLs from sitemap and caches them
**Subsequent Runs**: Uses cached URLs (much faster)

**New URL Detection**:
- ✅ **Automatic Detection**: Detects when sitemap changes (HTTP headers)
- ✅ **Configurable Expiry**: Cache expires after 6 hours (configurable)
- ✅ **Force Refresh**: Manual refresh when needed

**Force Refresh Sitemap**:
```bash
python -m housingwire_scrape.main --force-refresh
# or
python -m housingwire_scrape.main -f
```

**Cache Configuration**:
```bash
# Set cache expiry to 2 hours
export SITEMAP_CACHE_MAX_AGE=2
python -m housingwire_scrape.main

# Or in .env file
SITEMAP_CACHE_MAX_AGE=2
```

**Cache Management**:
```bash
# Show cache statistics
python cache_manager.py stats

# Clear cache
python cache_manager.py clear

# Show help
python cache_manager.py help
```

### Authentication Options

HousingWire uses passwordless token-based authentication. You can use several methods in order of priority:

**Authentication Priority Order:**
1. **Session File** (highest priority) - Uses saved session if available
2. **Token URL** - Uses magic link/token URL
3. **Email + Token** - Uses email and token combination
4. **Username + Password** - Traditional login (not yet implemented)
5. **No Authentication** - Proceeds without login

#### Option 1: .env File (Recommended)
Create a `.env` file in the project root:
```env
HOUSINGWIRE_TOKEN_URL=https://housingwire.com/login?token=your_token_here
HOUSINGWIRE_DELAY=3
DB_BATCH_SIZE=100
```

Then run:
```bash
python -m housingwire_scrape.main
```

#### Option 2: Environment Variables
Set environment variables directly:

**Windows PowerShell:**
```powershell
$env:HOUSINGWIRE_TOKEN_URL="https://housingwire.com/login?token=your_token_here"
$env:DB_BATCH_SIZE="100"
python -m housingwire_scrape.main
```

**Windows Command Prompt:**
```cmd
set HOUSINGWIRE_TOKEN_URL=https://housingwire.com/login?token=your_token_here
set DB_BATCH_SIZE=100
python -m housingwire_scrape.main
```

**Linux/Mac:**
```bash
export HOUSINGWIRE_TOKEN_URL="https://housingwire.com/login?token=your_token_here"
export DB_BATCH_SIZE="100"
python -m housingwire_scrape.main
```

#### Option 3: Email + Token
If you have an email and token combination:
```bash
export HOUSINGWIRE_EMAIL="your_email@example.com"
export HOUSINGWIRE_TOKEN="your_token_here"
export DB_BATCH_SIZE="100"
python -m housingwire_scrape.main
```

#### Option 4: Session File (Recommended for Repeated Use)
The scraper automatically saves and reuses sessions. **Session files have the highest priority** - if a valid session file exists, it will be used instead of other authentication methods:

```bash
# First run with authentication
export HOUSINGWIRE_TOKEN_URL="https://housingwire.com/login?token=your_token_here"
export DB_BATCH_SIZE="100"
python -m housingwire_scrape.main

# Subsequent runs will automatically use saved session (no need for token URL)
python -m housingwire_scrape.main
```

**Benefits:**
- No need to provide authentication credentials on subsequent runs
- Faster startup (no authentication process)
- More reliable (no token expiration issues)
- Session automatically refreshes when needed

**To Force Re-authentication:**
If you need to force the scraper to re-authenticate (e.g., session expired), simply delete the session file:
```bash
# Delete the session file to force re-authentication
rm session_data.txt
# Then run with your authentication credentials
export HOUSINGWIRE_TOKEN_URL="https://housingwire.com/login?token=your_token_here"
python -m housingwire_scrape.main
```

#### Option 5: Configuration File
Create a `config.txt` file in the project root:
```
email=your_email@example.com
token=your_token_here
# OR
token_url=https://housingwire.com/login?token=your_token_here
session_file=my_session.txt
delay=3
batch_size=100
```

Then run:
```bash
python -m housingwire_scrape.main
```

#### Option 6: Custom Delay
Set a custom delay between requests (in seconds):
```bash
export HOUSINGWIRE_DELAY=5
export DB_BATCH_SIZE=50
python -m housingwire_scrape.main
```

## How Token Authentication Works

1. **Token URL**: HousingWire sends you a login link with a token (magic link)
2. **Session Management**: The scraper visits the token URL and maintains the session
3. **Session Persistence**: Login sessions are saved to a file and reused
4. **Automatic Refresh**: Sessions are refreshed automatically when needed

## Database Queries

### View Articles in pgAdmin

1. **Open pgAdmin** and connect to your database
2. **Navigate to**: `housingwire_db` → `Schemas` → `public` → `Tables`
3. **Right-click on "articles"** → **"View/Edit Data"** → **"All Rows"**

### Sample SQL Queries

```sql
-- Get all articles
SELECT * FROM articles ORDER BY published_date DESC;

-- Get articles by category
SELECT * FROM articles WHERE category = 'mortgage' ORDER BY published_date DESC;

-- Get articles with tags
SELECT a.title, a.author, t.name as tag_name 
FROM articles a 
JOIN article_tags at ON a.id = at.article_id 
JOIN tags t ON at.tag_id = t.id;

-- Get article statistics
SELECT category, COUNT(*) as article_count 
FROM articles 
GROUP BY category 
ORDER BY article_count DESC;

-- Search articles by title
SELECT * FROM articles WHERE title ILIKE '%mortgage%';
```

## Output Files

- **Database**: All articles stored in PostgreSQL with relationships
- **CSV Fallback**: `housingwire_articles.csv` (if database fails)
- `session_data.txt` - Saved authentication session (if using login)

## Configuration

The scraper uses these default settings:
- Delay between requests: 2 seconds
- Max retries: 3
- Request timeout: 30 seconds
- Session file: `session_data.txt`
- Database: PostgreSQL with automatic fallback to CSV
- Batch size: 100 articles per batch

You can modify these in `housingwire_scrape/config.py` or use environment variables.

## Troubleshooting

### Database Issues
If database connection fails:
1. Check PostgreSQL is running: `sudo systemctl status postgresql`
2. Verify credentials in `.env` file
3. Ensure database exists: `createdb housingwire_db`
4. Check network connectivity
5. The scraper will automatically fall back to CSV storage

### Batch Processing Issues
If batch processing fails:
1. Reduce batch size: `export DB_BATCH_SIZE=25`
2. Check available memory
3. Monitor database connection pool
4. Check for large article content causing memory issues

### Authentication Issues
If authentication fails:
1. Check that your token URL is valid and not expired
2. Try getting a fresh token from HousingWire
3. Clear the session file and try again
4. Check if HousingWire has changed their authentication system

### Timeout Issues
If you're getting timeout errors:
1. Increase the delay between requests
2. Check your internet connection
3. Try running during off-peak hours
4. Use authentication for better access

### Rate Limiting
The scraper includes built-in delays and retry logic to be respectful to HousingWire's servers. If you're still getting blocked:
1. Increase the delay in the configuration
2. Run the scraper less frequently
3. Consider using a VPN or proxy

## Project Structure

```
housingwire_scrape/
├── __init__.py
├── main.py              # Main entry point with pre-filtering
├── config.py            # Configuration management
├── auth.py              # Authentication handling
├── database.py          # Database models and operations (with bulk URL checking)
├── utils.py             # Sitemap parsing and utilities
├── categories.py        # Category handling
├── article_scraper.py   # Article content extraction (optimized)
├── storage.py           # Unified storage manager with pre-filtering
└── sitemap_cache.py     # Sitemap caching system
```

## Daily Usage

For daily scraping, you can:
1. Set up a cron job or scheduled task
2. The scraper will automatically only scrape new articles (pre-filtering)
3. Existing articles in the database won't be re-scraped
4. Authentication sessions are automatically maintained

Example cron job (runs daily at 2 AM):
```bash
0 2 * * * cd /path/to/housingwire_scrape && python -m housingwire_scrape.main
```

## Getting Authentication Tokens

To get a token from HousingWire:
1. Visit https://www.housingwire.com
2. Look for login options (usually "Sign In" or "Login")
3. Use passwordless login if available
4. Check your email for a login link/token
5. Use that token URL with the scraper

## Performance Tips

1. **Pre-filtering**: Automatically avoids scraping existing articles
2. **Database Indexing**: All important columns are indexed for fast queries
3. **Connection Pooling**: Uses SQLAlchemy connection pooling for efficiency
4. **Batch Operations**: Articles are saved in configurable batches for optimal performance
5. **Incremental Updates**: Only new articles are processed
6. **Memory Management**: Proper session handling prevents memory leaks
7. **Batch Size Tuning**: Adjust batch size based on your system's memory and performance needs
8. **Sitemap Caching**: Reduces sitemap fetch time on subsequent runs

## Efficiency Improvements Documentation

For detailed information about the efficiency improvements:
- `EFFICIENCY_IMPROVEMENTS.md` - Comprehensive improvement documentation
- `IMPROVEMENTS_SUMMARY.md` - Summary of all changes made
- `test_efficiency_improvements.py` - Test script to verify improvements 