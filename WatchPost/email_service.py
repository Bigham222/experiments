import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def send_event_notification(user_email, event_description, article_title, article_url, article_description=None):
    """
    Send email notification to user when an event is detected in the news
    
    Args:
        user_email: Recipient email address
        event_description: The event being monitored
        article_title: Title of the news article
        article_url: URL to the article
        article_description: Optional article description/excerpt
    """
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'🔔 WatchPost Alert: {event_description}'
        msg['From'] = Config.EMAIL_FROM
        msg['To'] = user_email
        
        # Create email body
        text_body = f"""
WatchPost Event Alert

Your event has been detected in the news!

Event: {event_description}

Article: {article_title}
{article_description if article_description else ''}

Read more: {article_url}

---
WatchPost - Your lookout for news that matters
Manage your alerts: http://localhost:5000/dashboard
"""
        
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background-color: #0d6efd; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
        .content {{ background-color: #f8f9fa; padding: 20px; }}
        .event-box {{ background-color: white; border-left: 4px solid #0d6efd; padding: 15px; margin: 20px 0; }}
        .article-box {{ background-color: white; padding: 15px; margin: 20px 0; border-radius: 5px; }}
        .button {{ display: inline-block; background-color: #0d6efd; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; margin: 10px 0; }}
        .footer {{ text-align: center; padding: 20px; color: #6c757d; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔔 WatchPost Alert</h1>
        </div>
        <div class="content">
            <h2>Your event has been detected in the news!</h2>
            
            <div class="event-box">
                <strong>Event:</strong><br>
                {event_description}
            </div>
            
            <div class="article-box">
                <h3>{article_title}</h3>
                {f'<p>{article_description}</p>' if article_description else ''}
                <a href="{article_url}" class="button">Read Full Article</a>
            </div>
        </div>
        <div class="footer">
            <p>WatchPost - Your lookout for news that matters</p>
            <p><a href="http://localhost:5000/dashboard">Manage your alerts</a></p>
        </div>
    </div>
</body>
</html>
"""
        
        # Attach both plain text and HTML versions
        part1 = MIMEText(text_body, 'plain')
        part2 = MIMEText(html_body, 'html')
        msg.attach(part1)
        msg.attach(part2)
        
        # Send email
        if not Config.EMAIL_USER or not Config.EMAIL_PASSWORD:
            logger.warning(f"Email credentials not configured. Would have sent email to {user_email}")
            logger.info(f"Event: {event_description}")
            logger.info(f"Article: {article_title} - {article_url}")
            return False
        
        with smtplib.SMTP(Config.EMAIL_HOST, Config.EMAIL_PORT) as server:
            server.starttls()
            server.login(Config.EMAIL_USER, Config.EMAIL_PASSWORD)
            server.send_message(msg)
        
        logger.info(f"Email sent successfully to {user_email} for event: {event_description}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email to {user_email}: {str(e)}")
        return False
