# WatchPost 🔭

**Your lookout for news that matters**

WatchPost is a web application that monitors news sources and sends you email notifications when events you care about appear in the news. Create custom event alerts like "alien invasion", "Bitcoin reaches $100k", or "SpaceX Mars landing" and get instant notifications when they happen.

## Features

- 🔐 **User Authentication** - Secure registration and login system
- 📝 **Event Management** - Create, pause, and delete event alerts
- 🔍 **News Monitoring** - Automatic scanning of news sources every 30 minutes (configurable)
- 📧 **Email Notifications** - Beautiful HTML email alerts with article links
- 📊 **Dashboard** - Track your events and notification history
- 🎯 **Smart Matching** - Keyword extraction and intelligent article matching

## Technology Stack

- **Backend**: Python Flask
- **Database**: SQLite with SQLAlchemy ORM
- **News API**: NewsAPI.org
- **Email**: SMTP (Gmail or SendGrid)
- **Scheduler**: APScheduler for background jobs
- **Frontend**: HTML/CSS/JavaScript with Bootstrap 5

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- A Gmail account (or SendGrid account) for sending emails
- NewsAPI.org account (free tier available)

## Installation

### 1. Clone or Download the Project

```bash
cd C:\Users\austi\Desktop\Projects\WatchPost
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up NewsAPI

1. Go to https://newsapi.org/register
2. Sign up for a free account
3. Copy your API key (you get 100 requests/day on the free tier)

### 4. Set Up Email Service

#### Option A: Gmail (Recommended for Testing)

1. Go to your Google Account settings
2. Navigate to **Security** → **2-Step Verification**
3. Scroll down to **App Passwords**
4. Generate a new app password for "Mail"
5. Copy the 16-character password (remove spaces)

#### Option B: SendGrid (Better for Production)

1. Sign up at https://sendgrid.com
2. Get an API key from the dashboard
3. Configure SendGrid in your .env file

### 5. Configure Environment Variables

1. Copy the example environment file:
   ```bash
   copy .env.example .env
   ```

2. Edit `.env` and fill in your credentials:
   ```env
   # Flask Configuration
   SECRET_KEY=your-random-secret-key-here-make-it-long-and-random
   FLASK_ENV=development

   # Database (leave as-is for SQLite)
   DATABASE_URL=sqlite:///instance/watchpost.db

   # NewsAPI Configuration
   NEWS_API_KEY=your-newsapi-key-here

   # Email Configuration (Gmail)
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_USER=your-email@gmail.com
   EMAIL_PASSWORD=your-gmail-app-password
   EMAIL_FROM=WatchPost Notifications <your-email@gmail.com>

   # Monitoring Configuration (in minutes)
   CHECK_INTERVAL_MINUTES=30
   ```

**Important**: Generate a strong SECRET_KEY. You can use Python:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 6. Initialize the Database

The database will be automatically created when you first run the app. The SQLite database file will be stored in `instance/watchpost.db`.

## Running the Application

### Start the Server

```bash
python app.py
```

You should see:
```
Database initialized!
Scheduler started - checking news every 30 minutes
 * Running on http://127.0.0.1:5000
```

### Access the Website

Open your browser and go to:
```
http://localhost:5000
```

## Usage Guide

### 1. Create an Account

1. Click **Register** on the homepage
2. Enter your email and password (minimum 6 characters)
3. Click **Register**

### 2. Create Event Alerts

1. Log in to your account
2. On the dashboard, enter an event description like:
   - "Alien invasion or UFO disclosure"
   - "Bitcoin reaches $100,000"
   - "SpaceX launches Starship to Mars"
   - "Major earthquake in California"
3. Click **Create Alert**

The system will automatically extract keywords from your description.

### 3. Manage Your Events

- **Pause**: Click the pause button to temporarily stop monitoring an event
- **Activate**: Click the play button to resume monitoring
- **Delete**: Click the trash button to permanently remove an event

### 4. Receive Notifications

- WatchPost checks news every 30 minutes (configurable)
- When a match is found, you'll receive an email with:
  - The matched event
  - Article title and description
  - Link to read the full article
- Notifications are also visible in your dashboard

## Configuration Options

Edit `.env` to customize:

- `CHECK_INTERVAL_MINUTES`: How often to check news (default: 30 minutes)
- `EMAIL_HOST` / `EMAIL_PORT`: SMTP server settings
- `DATABASE_URL`: Database connection string

## Project Structure

```
WatchPost/
├── app.py                 # Main Flask application
├── models.py              # Database models (User, Event, Notification)
├── config.py              # Configuration management
├── news_monitor.py        # News monitoring and matching logic
├── email_service.py       # Email notification service
├── scheduler.py           # Background job scheduler
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore rules
├── README.md             # This file
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   └── dashboard.html
├── static/               # Static files (CSS, JS, images)
└── instance/             # Instance-specific files (database)
    └── watchpost.db
```

## Troubleshooting

### Email Not Sending

- **Check credentials**: Make sure your Gmail app password is correct
- **2FA required**: Gmail requires 2-Step Verification to use app passwords
- **Check logs**: Look for error messages in the console
- **Test mode**: If email isn't configured, notifications are logged to console

### NewsAPI Errors

- **Rate limit**: Free tier has 100 requests/day limit
- **Invalid key**: Double-check your API key in `.env`
- **No results**: Try different keywords or check NewsAPI status

### Database Issues

- **Delete and recreate**: Delete `instance/watchpost.db` and restart the app
- **Permissions**: Make sure the `instance/` directory is writable

## Development

### Running Tests Manually

Test the news monitor directly:
```bash
python news_monitor.py
```

### Database Migrations

If you modify `models.py`, you may need to delete the database and recreate it:
```bash
rm instance/watchpost.db
python app.py
```

For production, consider using Flask-Migrate for proper migrations.

## Limitations

- **Free NewsAPI tier**: 100 requests/day, ~3-4 events checked hourly
- **Keyword matching**: Simple keyword-based matching (can be improved with NLP)
- **English only**: NewsAPI searches English language articles by default
- **24-hour window**: Only checks news from the last 24 hours

## Future Improvements

- [ ] Advanced NLP for better event matching
- [ ] Multiple news sources beyond NewsAPI
- [ ] SMS/push notifications in addition to email
- [ ] Event categories and tags
- [ ] User notification preferences
- [ ] Admin dashboard
- [ ] API for programmatic access

## Security Notes

- **Never commit `.env`**: Your API keys and passwords are in `.env` which is gitignored
- **Production deployment**: Use a proper WSGI server (Gunicorn, uWSGI) instead of Flask's dev server
- **HTTPS**: Always use HTTPS in production
- **Secure SECRET_KEY**: Generate a strong random secret key

## License

This project is open source and available for personal and educational use.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review NewsAPI documentation: https://newsapi.org/docs
3. Check Flask documentation: https://flask.palletsprojects.com/

---

**WatchPost** - Never miss the news that matters to you! 🔭
