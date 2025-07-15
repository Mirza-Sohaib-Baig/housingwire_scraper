# HousingWire Scraper

A modular Python scraper for HousingWire that extracts all articles and organizes them by category.

## Features

- **Sitemap-based scraping**: Uses HousingWire's sitemap for efficient article discovery
- **Full content extraction**: Gets title, author, date, category, full content, summary, and tags
- **Incremental scraping**: Only scrapes new articles to avoid duplicates
- **Category organization**: Saves articles both in a main CSV and separate files by category
- **Robust error handling**: Retry logic and proper delays to handle timeouts
- **Token-based authentication**: Supports passwordless login with tokens and session management

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the scraper without authentication:
```bash
python -m housingwire_scrape.main
```

### Authentication Options

HousingWire uses passwordless token-based authentication. You can use several methods:

#### Option 1: .env File (Recommended)
Create a `.env` file in the project root:
```env
HOUSINGWIRE_TOKEN_URL=https://housingwire.com/login?token=your_token_here
HOUSINGWIRE_DELAY=3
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
python -m housingwire_scrape.main
```

**Windows Command Prompt:**
```cmd
set HOUSINGWIRE_TOKEN_URL=https://housingwire.com/login?token=your_token_here
python -m housingwire_scrape.main
```

**Linux/Mac:**
```bash
export HOUSINGWIRE_TOKEN_URL="https://housingwire.com/login?token=your_token_here"
python -m housingwire_scrape.main
```

#### Option 3: Email + Token
If you have an email and token combination:
```bash
export HOUSINGWIRE_EMAIL="your_email@example.com"
export HOUSINGWIRE_TOKEN="your_token_here"
python -m housingwire_scrape.main
```

#### Option 4: Session File
The scraper automatically saves and reuses sessions. Just run it once with authentication, and it will remember your login:
```bash
# First run with authentication
export HOUSINGWIRE_TOKEN_URL="https://housingwire.com/login?token=your_token_here"
python -m housingwire_scrape.main

# Subsequent runs will use saved session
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
```

Then run:
```bash
python -m housingwire_scrape.main
```

#### Option 6: Custom Delay
Set a custom delay between requests (in seconds):
```bash
export HOUSINGWIRE_DELAY=5
python -m housingwire_scrape.main
```

## How Token Authentication Works

1. **Token URL**: HousingWire sends you a login link with a token (magic link)
2. **Session Management**: The scraper visits the token URL and maintains the session
3. **Session Persistence**: Login sessions are saved to a file and reused
4. **Automatic Refresh**: Sessions are refreshed automatically when needed

## Output Files

- `housingwire_articles.csv` - All articles in one file
- `housingwire_articles_[category].csv` - Separate files for each category
- `session_data.txt` - Saved authentication session (if using login)

## Configuration

The scraper uses these default settings:
- Delay between requests: 2 seconds
- Max retries: 3
- Request timeout: 30 seconds
- Session file: `session_data.txt`

You can modify these in `housingwire_scrape/config.py` or use environment variables.

## Troubleshooting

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
├── main.py              # Main entry point
├── config.py            # Configuration management
├── auth.py              # Authentication handling
├── utils.py             # Sitemap parsing and utilities
├── categories.py        # Category handling
├── article_scraper.py   # Article content extraction
└── storage.py           # CSV storage functions
```

## Daily Usage

For daily scraping, you can:
1. Set up a cron job or scheduled task
2. The scraper will automatically only scrape new articles
3. Existing articles in the CSV won't be re-scraped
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