from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import Config
from models import db, User, Event, Notification
from email_validator import validate_email, EmailNotValidError
from scheduler import start_scheduler
import re

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Helper function to extract keywords from event description
def extract_keywords(description):
    """Extract important keywords from event description"""
    # Remove common words and extract meaningful keywords
    common_words = {'a', 'an', 'the', 'is', 'are', 'was', 'were', 'be', 'been', 
                    'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                    'would', 'should', 'could', 'may', 'might', 'must', 'can',
                    'if', 'when', 'me', 'my', 'i', 'you', 'your', 'it', 'its'}
    
    # Convert to lowercase and split into words
    words = re.findall(r'\b[a-z]+\b', description.lower())
    
    # Filter out common words and keep meaningful keywords
    keywords = [word for word in words if word not in common_words and len(word) > 2]
    
    # Return unique keywords as comma-separated string
    return ','.join(list(dict.fromkeys(keywords)))  # Preserve order while removing duplicates


# Routes
@app.route('/')
def index():
    """Landing page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not email or not password:
            flash('Email and password are required.', 'danger')
            return render_template('register.html')
        
        # Validate email format
        try:
            validate_email(email)
        except EmailNotValidError:
            flash('Invalid email address.', 'danger')
            return render_template('register.html')
        
        # Check password length
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html')
        
        # Check password match
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please login.', 'warning')
            return redirect(url_for('login'))
        
        # Create new user
        user = User(email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        if not email or not password:
            flash('Email and password are required.', 'danger')
            return render_template('login.html')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard showing events and notifications"""
    events = Event.query.filter_by(user_id=current_user.id).order_by(Event.created_at.desc()).all()
    
    # Get recent notifications for this user's events
    event_ids = [event.id for event in events]
    recent_notifications = Notification.query.filter(
        Notification.event_id.in_(event_ids)
    ).order_by(Notification.sent_at.desc()).limit(10).all() if event_ids else []
    
    return render_template('dashboard.html', events=events, notifications=recent_notifications)


@app.route('/events/create', methods=['POST'])
@login_required
def create_event():
    """Create a new event to monitor"""
    description = request.form.get('description', '').strip()
    
    if not description:
        flash('Event description is required.', 'danger')
        return redirect(url_for('dashboard'))
    
    if len(description) < 5:
        flash('Event description must be at least 5 characters.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Extract keywords from description
    keywords = extract_keywords(description)
    
    if not keywords:
        flash('Could not extract keywords from description. Please be more specific.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Create event
    event = Event(
        user_id=current_user.id,
        description=description,
        keywords=keywords,
        active=True
    )
    db.session.add(event)
    db.session.commit()
    
    flash(f'Event created! Monitoring for: {description}', 'success')
    return redirect(url_for('dashboard'))


@app.route('/events/<int:event_id>/toggle', methods=['POST'])
@login_required
def toggle_event(event_id):
    """Toggle event active status"""
    event = Event.query.get_or_404(event_id)
    
    # Check ownership
    if event.user_id != current_user.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('dashboard'))
    
    event.active = not event.active
    db.session.commit()
    
    status = 'activated' if event.active else 'deactivated'
    flash(f'Event {status}.', 'success')
    return redirect(url_for('dashboard'))


@app.route('/events/<int:event_id>/delete', methods=['POST'])
@login_required
def delete_event(event_id):
    """Delete an event"""
    event = Event.query.get_or_404(event_id)
    
    # Check ownership
    if event.user_id != current_user.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('dashboard'))
    
    db.session.delete(event)
    db.session.commit()
    
    flash('Event deleted.', 'success')
    return redirect(url_for('dashboard'))


# API endpoint for monitoring service
@app.route('/api/active-events')
def get_active_events():
    """Get all active events for monitoring (internal API)"""
    events = Event.query.filter_by(active=True).all()
    return jsonify([{
        'id': event.id,
        'user_id': event.user_id,
        'user_email': event.user.email,
        'description': event.description,
        'keywords': event.keywords.split(',')
    } for event in events])


# Initialize database
def init_db():
    """Initialize the database"""
    with app.app_context():
        db.create_all()
        print("Database initialized!")


if __name__ == '__main__':
    init_db()
    # Start the background scheduler for news monitoring
    start_scheduler(app)
    app.run(debug=True, port=5000)
