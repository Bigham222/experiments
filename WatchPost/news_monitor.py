import requests
from datetime import datetime, timedelta
from config import Config
from models import db, Event, Notification
from email_service import send_event_notification
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def check_news_for_events():
    """
    Main function to check news for all active events
    This function is called by the scheduler
    """
    logger.info("Starting news check cycle...")
    
    if not Config.NEWS_API_KEY:
        logger.error("NEWS_API_KEY not configured!")
        return
    
    # Get all active events
    active_events = Event.query.filter_by(active=True).all()
    
    if not active_events:
        logger.info("No active events to monitor")
        return
    
    logger.info(f"Checking {len(active_events)} active events")
    
    for event in active_events:
        try:
            check_event_in_news(event)
        except Exception as e:
            logger.error(f"Error checking event {event.id}: {str(e)}")
    
    logger.info("News check cycle completed")


def check_event_in_news(event):
    """
    Check if a specific event appears in recent news
    
    Args:
        event: Event model instance
    """
    logger.info(f"Checking event: {event.description}")
    
    # Build search query from keywords
    keywords = event.keywords.split(',')
    query = ' OR '.join(keywords[:5])  # Use top 5 keywords to avoid too broad searches
    
    # Search news from last 24 hours
    from_date = (datetime.now() - timedelta(hours=24)).strftime('%Y-%m-%d')
    
    # Call NewsAPI
    params = {
        'q': query,
        'from': from_date,
        'sortBy': 'publishedAt',
        'language': 'en',
        'apiKey': Config.NEWS_API_KEY,
        'pageSize': 20  # Get top 20 recent articles
    }
    
    try:
        response = requests.get(Config.NEWS_API_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data['status'] != 'ok':
            logger.error(f"NewsAPI error: {data.get('message', 'Unknown error')}")
            return
        
        articles = data.get('articles', [])
        logger.info(f"Found {len(articles)} articles for query: {query}")
        
        # Check each article for matches
        for article in articles:
            if is_article_match(event, article):
                # Check if we already notified about this article
                existing = Notification.query.filter_by(
                    event_id=event.id,
                    article_url=article['url']
                ).first()
                
                if existing:
                    logger.info(f"Already notified about article: {article['title']}")
                    continue
                
                # Send notification
                logger.info(f"Match found! Sending notification for: {article['title']}")
                send_notification(event, article)
    
    except requests.RequestException as e:
        logger.error(f"Failed to fetch news: {str(e)}")


def is_article_match(event, article):
    """
    Determine if an article matches the event
    
    Args:
        event: Event model instance
        article: Article dictionary from NewsAPI
    
    Returns:
        bool: True if article matches event
    """
    # Get text to search in (title + description)
    title = (article.get('title') or '').lower()
    description = (article.get('description') or '').lower()
    content = (article.get('content') or '').lower()
    
    search_text = f"{title} {description} {content}"
    
    # Check if multiple keywords appear in the article
    keywords = event.keywords.split(',')
    matches = sum(1 for keyword in keywords if keyword.lower() in search_text)
    
    # Require at least 2 keyword matches or 1 match if only 1-2 keywords total
    threshold = 1 if len(keywords) <= 2 else 2
    
    return matches >= threshold


def send_notification(event, article):
    """
    Send notification and record it in database
    
    Args:
        event: Event model instance
        article: Article dictionary from NewsAPI
    """
    # Send email
    email_sent = send_event_notification(
        user_email=event.user.email,
        event_description=event.description,
        article_title=article['title'],
        article_url=article['url'],
        article_description=article.get('description')
    )
    
    # Record notification in database
    notification = Notification(
        event_id=event.id,
        article_url=article['url'],
        article_title=article['title'],
        article_description=article.get('description'),
        article_published_at=parse_date(article.get('publishedAt'))
    )
    
    db.session.add(notification)
    db.session.commit()
    
    logger.info(f"Notification recorded for event {event.id}")


def parse_date(date_str):
    """Parse ISO date string to datetime object"""
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, '%Y-%m-%dT%H:%M:%SZ')
    except:
        return None


if __name__ == '__main__':
    # For testing - run news check once
    from app import app
    with app.app_context():
        check_news_for_events()
