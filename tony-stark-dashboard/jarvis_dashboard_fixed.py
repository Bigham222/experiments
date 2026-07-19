import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import json
import os
import imaplib
import email
from email.header import decode_header
import threading
import time
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import subprocess
import re
import traceback

class JarvisDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("J.A.R.V.I.S. Dashboard")
        self.root.geometry("1400x900")
        self.root.configure(bg='#0a0e27')
        
        # Data storage
        self.data = {
            'gmail_unread': 0,
            'outlook_unread': 0,
            'todos': [],
            'weather': 'Loading...',
            'headlines': [],
            'youtube_unwatched': 0,
            'last_update': ''
        }
        
        # Config file for email credentials
        self.config_file = 'dashboard_config.json'
        self.load_config()
        
        # Create UI
        self.create_widgets()
        
        # Start data fetching
        self.root.after(1000, self.fetch_all_data)
        
        # Auto-refresh every 5 minutes
        self.auto_refresh()
    
    def load_config(self):
        """Load saved email credentials"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    self.config = json.load(f)
            except:
                self.config = {}
        else:
            self.config = {}
    
    def save_config(self):
        """Save email credentials"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def create_widgets(self):
        # Top header with JARVIS branding
        header = tk.Frame(self.root, bg='#1a2332', height=80)
        header.pack(fill='x', side='top')
        header.pack_propagate(False)
        
        title_label = tk.Label(header, text="J.A.R.V.I.S.", 
                              font=('Orbitron', 36, 'bold'),
                              bg='#1a2332', fg='#00d9ff')
        title_label.pack(side='left', padx=30, pady=10)
        
        subtitle = tk.Label(header, text="Just A Rather Very Intelligent System",
                           font=('Courier', 12, 'italic'),
                           bg='#1a2332', fg='#00a8cc')
        subtitle.place(x=30, y=55)
        
        # Time display
        self.time_label = tk.Label(header, text="", 
                                   font=('Courier', 16, 'bold'),
                                   bg='#1a2332', fg='#00d9ff')
        self.time_label.pack(side='right', padx=30)
        self.update_time()
        
        # Settings button
        settings_btn = tk.Button(header, text="⚙", font=('Arial', 24),
                                bg='#1a2332', fg='#00d9ff', bd=0,
                                activebackground='#2a3342', activeforeground='#00d9ff',
                                command=self.open_settings, cursor='hand2')
        settings_btn.pack(side='right', padx=10)
        
        # Refresh button
        refresh_btn = tk.Button(header, text="↻", font=('Arial', 24),
                               bg='#1a2332', fg='#00d9ff', bd=0,
                               activebackground='#2a3342', activeforeground='#00d9ff',
                               command=self.manual_refresh, cursor='hand2')
        refresh_btn.pack(side='right', padx=10)
        
        # Main content area
        content = tk.Frame(self.root, bg='#0a0e27')
        content.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Top row - Email & YouTube
        top_row = tk.Frame(content, bg='#0a0e27')
        top_row.pack(fill='x', pady=10)
        
        # Gmail panel with mark as read button
        gmail_container = tk.Frame(top_row, bg='#0a0e27')
        gmail_container.pack(side='left', padx=10, fill='both', expand=True)
        
        self.gmail_panel = self.create_panel(gmail_container, "GMAIL", "0", "unread emails")
        self.gmail_panel.pack(fill='both', expand=True)
        
        # Mark all as read button for Gmail
        gmail_btn = tk.Button(gmail_container, text="✓ Mark All Read", font=('Courier', 9),
                             bg='#2a3342', fg='#00d9ff', bd=0,
                             activebackground='#3a4352', activeforeground='#00d9ff',
                             command=self.mark_gmail_as_read, cursor='hand2',
                             pady=5)
        gmail_btn.pack(pady=5)
        
        # YouTube panel
        self.youtube_panel = self.create_panel(top_row, "YOUTUBE", "0", "unwatched videos")
        self.youtube_panel.pack(side='left', padx=10, fill='both', expand=True)
        
        # Middle row - Weather & Todos
        middle_row = tk.Frame(content, bg='#0a0e27')
        middle_row.pack(fill='both', expand=True, pady=10)
        
        # Weather panel
        weather_frame = self.create_info_panel(middle_row, "WEATHER")
        weather_frame.pack(side='left', padx=10, fill='both', expand=True)
        
        self.weather_text = tk.Text(weather_frame, font=('Courier', 12),
                                    bg='#1a2332', fg='#00d9ff',
                                    bd=0, highlightthickness=0,
                                    wrap='word', height=8)
        self.weather_text.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Todos panel
        todos_frame = self.create_info_panel(middle_row, "MICROSOFT TO-DO")
        todos_frame.pack(side='left', padx=10, fill='both', expand=True)
        
        self.todos_text = scrolledtext.ScrolledText(todos_frame, font=('Courier', 11),
                                                    bg='#1a2332', fg='#00d9ff',
                                                    bd=0, highlightthickness=0,
                                                    wrap='word', height=8)
        self.todos_text.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Bottom row - Headlines
        bottom_row = tk.Frame(content, bg='#0a0e27')
        bottom_row.pack(fill='both', expand=True, pady=10)
        
        headlines_frame = self.create_info_panel(bottom_row, "TRENDING HEADLINES")
        headlines_frame.pack(fill='both', expand=True, padx=10)
        
        self.headlines_text = scrolledtext.ScrolledText(headlines_frame, font=('Courier', 11),
                                                        bg='#1a2332', fg='#00d9ff',
                                                        bd=0, highlightthickness=0,
                                                        wrap='word', height=8)
        self.headlines_text.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Status bar
        status_bar = tk.Frame(self.root, bg='#1a2332', height=30)
        status_bar.pack(fill='x', side='bottom')
        status_bar.pack_propagate(False)
        
        self.status_label = tk.Label(status_bar, text="System Online",
                                     font=('Courier', 10),
                                     bg='#1a2332', fg='#00d9ff', anchor='w')
        self.status_label.pack(side='left', padx=20)
        
        self.refresh_label = tk.Label(status_bar, text="Next refresh: 5:00",
                                      font=('Courier', 10),
                                      bg='#1a2332', fg='#00d9ff')
        self.refresh_label.pack(side='right', padx=20)
    
    def create_panel(self, parent, title, value, subtitle):
        """Create a stat panel (for numbers)"""
        frame = tk.Frame(parent, bg='#1a2332', highlightbackground='#00d9ff',
                        highlightthickness=2)
        
        # Title
        title_label = tk.Label(frame, text=title, font=('Orbitron', 14, 'bold'),
                              bg='#1a2332', fg='#00a8cc')
        title_label.pack(pady=(15, 5))
        
        # Value (big number)
        value_label = tk.Label(frame, text=value, font=('Orbitron', 48, 'bold'),
                              bg='#1a2332', fg='#00d9ff')
        value_label.pack(pady=10)
        
        # Subtitle
        subtitle_label = tk.Label(frame, text=subtitle, font=('Courier', 11),
                                 bg='#1a2332', fg='#00a8cc')
        subtitle_label.pack(pady=(5, 15))
        
        # Store references
        frame.value_label = value_label
        
        return frame
    
    def create_info_panel(self, parent, title):
        """Create an info panel (for text content)"""
        frame = tk.Frame(parent, bg='#1a2332', highlightbackground='#00d9ff',
                        highlightthickness=2)
        
        # Title bar
        title_bar = tk.Frame(frame, bg='#0f1626', height=40)
        title_bar.pack(fill='x')
        title_bar.pack_propagate(False)
        
        title_label = tk.Label(title_bar, text=title, font=('Orbitron', 12, 'bold'),
                              bg='#0f1626', fg='#00d9ff')
        title_label.pack(side='left', padx=15, pady=8)
        
        return frame
    
    def update_time(self):
        """Update the time display"""
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%Y-%m-%d")
        self.time_label.config(text=f"{date_str} | {time_str}")
        self.root.after(1000, self.update_time)
    
    def open_settings(self):
        """Open settings dialog for email configuration"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Dashboard Settings")
        settings_window.geometry("500x700")
        settings_window.configure(bg='#0a0e27')
        
        # Title
        title = tk.Label(settings_window, text="Settings", font=('Orbitron', 20, 'bold'),
                        bg='#0a0e27', fg='#00d9ff')
        title.pack(pady=20)
        
        # Gmail settings
        gmail_frame = tk.LabelFrame(settings_window, text="Gmail (IMAP)", font=('Courier', 12, 'bold'),
                                    bg='#1a2332', fg='#00d9ff', bd=2)
        gmail_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(gmail_frame, text="Email:", bg='#1a2332', fg='#00a8cc', font=('Courier', 10)).pack(anchor='w', padx=10, pady=(10, 0))
        gmail_email = tk.Entry(gmail_frame, bg='#2a3342', fg='#00d9ff', font=('Courier', 10), insertbackground='#00d9ff')
        gmail_email.pack(fill='x', padx=10, pady=5)
        gmail_email.insert(0, self.config.get('gmail_email', ''))
        
        tk.Label(gmail_frame, text="App Password:", bg='#1a2332', fg='#00a8cc', font=('Courier', 10)).pack(anchor='w', padx=10)
        gmail_password = tk.Entry(gmail_frame, show='*', bg='#2a3342', fg='#00d9ff', font=('Courier', 10), insertbackground='#00d9ff')
        gmail_password.pack(fill='x', padx=10, pady=(5, 10))
        gmail_password.insert(0, self.config.get('gmail_password', ''))
        
        # YouTube tracker path
        youtube_frame = tk.LabelFrame(settings_window, text="YouTube Tracker", font=('Courier', 12, 'bold'),
                                      bg='#1a2332', fg='#00d9ff', bd=2)
        youtube_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(youtube_frame, text="Data Directory:", bg='#1a2332', fg='#00a8cc', font=('Courier', 10)).pack(anchor='w', padx=10, pady=(10, 0))
        youtube_path = tk.Entry(youtube_frame, bg='#2a3342', fg='#00d9ff', font=('Courier', 10), insertbackground='#00d9ff')
        youtube_path.pack(fill='x', padx=10, pady=(5, 10))
        default_youtube_path = r"C:\Users\austi\Desktop\Projects\youtube-channel-tracker\data"
        youtube_path.insert(0, self.config.get('youtube_data_path', default_youtube_path))
        
        # Test connection button
        test_btn = tk.Button(settings_window, text="Test Gmail Connection", font=('Orbitron', 10, 'bold'),
                            bg='#2a3342', fg='#00d9ff', bd=0,
                            activebackground='#3a4352', activeforeground='#00d9ff',
                            command=lambda: self.test_email_connections(gmail_email.get(), gmail_password.get()),
                            cursor='hand2', pady=8)
        test_btn.pack(pady=10, ipadx=15)
        
        # Save button
        def save_settings():
            self.config['gmail_email'] = gmail_email.get()
            self.config['gmail_password'] = gmail_password.get()
            self.config['youtube_data_path'] = youtube_path.get()
            self.save_config()
            messagebox.showinfo("Success", "Settings saved! Refreshing data...")
            settings_window.destroy()
            self.manual_refresh()
        
        save_btn = tk.Button(settings_window, text="Save Settings", font=('Orbitron', 12, 'bold'),
                            bg='#00d9ff', fg='#0a0e27', bd=0,
                            activebackground='#00a8cc', activeforeground='#0a0e27',
                            command=save_settings, cursor='hand2', pady=10)
        save_btn.pack(pady=20, ipadx=20)
        
        # Info label
        info_text = ("Note: Gmail requires App Password:\n\n"
                    "1. Go to Google Account → Security\n"
                    "2. Enable 2-Step Verification\n"
                    "3. Search for 'App Passwords'\n"
                    "4. Generate app password for Mail\n\n"
                    "Make sure IMAP is enabled in Gmail settings!")
        info_label = tk.Label(settings_window, text=info_text, font=('Courier', 8),
                             bg='#0a0e27', fg='#00a8cc', justify='left')
        info_label.pack(pady=10, padx=20)
    
    def test_email_connections(self, gmail_email, gmail_pass):
        """Test Gmail connection and show results"""
        result_window = tk.Toplevel(self.root)
        result_window.title("Connection Test")
        result_window.geometry("600x300")
        result_window.configure(bg='#0a0e27')
        
        text_widget = scrolledtext.ScrolledText(result_window, font=('Courier', 10),
                                               bg='#1a2332', fg='#00d9ff',
                                               wrap='word')
        text_widget.pack(fill='both', expand=True, padx=20, pady=20)
        
        def run_tests():
            # Test Gmail
            text_widget.insert(tk.END, "Testing Gmail connection...\n")
            text_widget.update()
            
            if gmail_email and gmail_pass:
                try:
                    mail = imaplib.IMAP4_SSL('imap.gmail.com', 993)
                    mail.login(gmail_email, gmail_pass)
                    mail.select('inbox')
                    status, messages = mail.search(None, 'UNSEEN')
                    count = len(messages[0].split())
                    mail.close()
                    mail.logout()
                    text_widget.insert(tk.END, f"✓ Gmail: SUCCESS! Found {count} unread emails\n\n")
                except Exception as e:
                    text_widget.insert(tk.END, f"✗ Gmail: FAILED\nError: {str(e)}\n\n")
            else:
                text_widget.insert(tk.END, "⊘ Gmail: No credentials provided\n\n")
            
            text_widget.insert(tk.END, "\n" + "="*50 + "\n")
            text_widget.insert(tk.END, "Common Issues:\n")
            text_widget.insert(tk.END, "- AUTHENTICATIONFAILED: Wrong password or not using App Password\n")
            text_widget.insert(tk.END, "- Connection error: Check internet or firewall\n")
            text_widget.insert(tk.END, "- IMAP not enabled: Enable in Gmail settings\n")
        
        threading.Thread(target=run_tests, daemon=True).start()
    
    def fetch_all_data(self):
        """Fetch all data in background thread"""
        self.status_label.config(text="Fetching data...")
        threading.Thread(target=self._fetch_thread, daemon=True).start()
    
    def _fetch_thread(self):
        """Background thread to fetch all data"""
        # Fetch Gmail
        try:
            gmail_count = self.fetch_gmail_unread()
            self.data['gmail_unread'] = gmail_count
            self.root.after(0, lambda: self.gmail_panel.value_label.config(text=str(gmail_count)))
        except Exception as e:
            print(f"Gmail error: {e}")
            print(traceback.format_exc())
            self.root.after(0, lambda: self.gmail_panel.value_label.config(text="--"))
        
        # Fetch YouTube
        try:
            youtube_count = self.fetch_youtube_unwatched()
            self.data['youtube_unwatched'] = youtube_count
            self.root.after(0, lambda: self.youtube_panel.value_label.config(text=str(youtube_count)))
        except Exception as e:
            print(f"YouTube error: {e}")
            self.root.after(0, lambda: self.youtube_panel.value_label.config(text="--"))
        
        # Fetch Weather
        try:
            weather = self.fetch_weather()
            self.data['weather'] = weather
            self.root.after(0, lambda: self.update_weather_display(weather))
        except Exception as e:
            print(f"Weather error: {e}")
            self.root.after(0, lambda: self.update_weather_display("Unable to fetch weather"))
        
        # Fetch Headlines
        try:
            headlines = self.fetch_headlines()
            self.data['headlines'] = headlines
            self.root.after(0, lambda: self.update_headlines_display(headlines))
        except Exception as e:
            print(f"Headlines error: {e}")
            self.root.after(0, lambda: self.update_headlines_display(["Unable to fetch headlines"]))
        
        # Fetch Todos
        try:
            todos = self.fetch_microsoft_todos()
            self.data['todos'] = todos
            self.root.after(0, lambda: self.update_todos_display(todos))
        except Exception as e:
            print(f"Todos error: {e}")
            self.root.after(0, lambda: self.update_todos_display(["Unable to fetch todos"]))
        
        self.data['last_update'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.root.after(0, lambda: self.status_label.config(text=f"Last update: {self.data['last_update']}"))
    
    def fetch_gmail_unread(self):
        """Fetch unread Gmail count via IMAP"""
        if not self.config.get('gmail_email') or not self.config.get('gmail_password'):
            return 0
        
        mail = imaplib.IMAP4_SSL('imap.gmail.com', 993)
        mail.login(self.config['gmail_email'], self.config['gmail_password'])
        mail.select('inbox')
        
        status, messages = mail.search(None, 'UNSEEN')
        unread_count = len(messages[0].split())
        
        mail.close()
        mail.logout()
        
        return unread_count
    
    def mark_gmail_as_read(self):
        """Mark all Gmail messages as read"""
        if not self.config.get('gmail_email') or not self.config.get('gmail_password'):
            messagebox.showwarning("Not Configured", "Please configure Gmail in settings first!")
            return
        
        response = messagebox.askyesno("Confirm", "Mark all Gmail messages as read?")
        if not response:
            return
        
        self.status_label.config(text="Marking emails as read...")
        threading.Thread(target=self._mark_gmail_as_read_thread, daemon=True).start()
    
    def _mark_gmail_as_read_thread(self):
        """Background thread to mark Gmail as read"""
        try:
            mail = imaplib.IMAP4_SSL('imap.gmail.com', 993)
            mail.login(self.config['gmail_email'], self.config['gmail_password'])
            mail.select('inbox')
            
            # Search for all unread messages
            status, messages = mail.search(None, 'UNSEEN')
            message_ids = messages[0].split()
            
            if message_ids:
                # Mark all as read
                for msg_id in message_ids:
                    mail.store(msg_id, '+FLAGS', '\\Seen')
                
                self.root.after(0, lambda: messagebox.showinfo("Success", 
                    f"Marked {len(message_ids)} emails as read!"))
            else:
                self.root.after(0, lambda: messagebox.showinfo("Info", "No unread emails to mark!"))
            
            mail.close()
            mail.logout()
            
            # Refresh the count
            self.root.after(0, self.manual_refresh)
            
        except Exception as e:
            print(f"Error marking emails as read: {e}")
            print(traceback.format_exc())
            self.root.after(0, lambda: messagebox.showerror("Error", 
                f"Failed to mark emails as read:\n{str(e)}"))
        finally:
            self.root.after(0, lambda: self.status_label.config(text="Ready"))
    
    def fetch_youtube_unwatched(self):
        """Read YouTube unwatched count from JSON file"""
        youtube_data_path = self.config.get('youtube_data_path', 
                                           r"C:\Users\austi\Desktop\Projects\youtube-channel-tracker\data")
        config_file = os.path.join(youtube_data_path, 'channels_config.json')
        
        if not os.path.exists(config_file):
            return 0
        
        with open(config_file, 'r') as f:
            channels = json.load(f)
        
        total = sum(ch.get('unwatched', 0) for ch in channels.values())
        return total
    
    def fetch_weather(self):
        """Fetch weather by scraping wttr.in (no API needed)"""
        try:
            # Get location-based weather from wttr.in (text format)
            response = requests.get('https://wttr.in/?format=%l:+%C+%t+%w+%h', timeout=5)
            if response.status_code == 200:
                return response.text.strip()
            return "Weather unavailable"
        except:
            return "Weather unavailable"
    
    def fetch_headlines(self):
        """Fetch trending headlines by scraping news sites"""
        headlines = []
        
        try:
            # Scrape Google News
            response = requests.get('https://news.google.com/home?hl=en-US&gl=US&ceid=US:en', 
                                  headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find article headlines
            articles = soup.find_all('a', class_='gPFEn')[:10]
            for article in articles:
                headline = article.get_text()
                if headline:
                    headlines.append(headline.strip())
            
            if not headlines:
                # Fallback: try different selector
                articles = soup.find_all('h3')[:10]
                for article in articles:
                    headline = article.get_text()
                    if headline and len(headline) > 10:
                        headlines.append(headline.strip())
        except Exception as e:
            print(f"Google News scraping error: {e}")
        
        if not headlines:
            headlines = ["Unable to fetch headlines at this time"]
        
        return headlines[:10]
    
    def fetch_microsoft_todos(self):
        """Attempt to fetch Microsoft To-Do tasks"""
        todos = []
        
        # Check if manual JSON file exists
        manual_todos_file = 'todos.json'
        if os.path.exists(manual_todos_file):
            try:
                with open(manual_todos_file, 'r', encoding='utf-8') as f:
                    manual_todos = json.load(f)
                    if isinstance(manual_todos, list):
                        return manual_todos
            except Exception as e:
                print(f"Error reading todos.json: {e}")
        
        # Default message
        todos = [
            "No todos.json file found.",
            "",
            "To extract your Microsoft To-Do tasks:",
            "Run: .\\extract_todos.ps1",
            "",
            "Or manually create a todos.json file.",
            "See todos.json.example for format."
        ]
        
        return todos
    
    def update_weather_display(self, weather):
        """Update weather text display"""
        self.weather_text.delete('1.0', tk.END)
        self.weather_text.insert('1.0', weather)
    
    def update_headlines_display(self, headlines):
        """Update headlines text display"""
        self.headlines_text.delete('1.0', tk.END)
        for i, headline in enumerate(headlines, 1):
            self.headlines_text.insert(tk.END, f"{i}. {headline}\n\n")
    
    def update_todos_display(self, todos):
        """Update todos text display"""
        self.todos_text.delete('1.0', tk.END)
        for todo in todos:
            self.todos_text.insert(tk.END, f"• {todo}\n")
    
    def manual_refresh(self):
        """Manually trigger data refresh"""
        self.fetch_all_data()
        self.countdown_seconds = 300  # Reset timer
    
    def auto_refresh(self):
        """Auto-refresh every 5 minutes"""
        if not hasattr(self, 'countdown_seconds'):
            self.countdown_seconds = 300
        
        if self.countdown_seconds <= 0:
            self.fetch_all_data()
            self.countdown_seconds = 300
        else:
            self.countdown_seconds -= 1
            minutes = self.countdown_seconds // 60
            seconds = self.countdown_seconds % 60
            self.refresh_label.config(text=f"Next refresh: {minutes}:{seconds:02d}")
        
        self.root.after(1000, self.auto_refresh)

if __name__ == "__main__":
    root = tk.Tk()
    app = JarvisDashboard(root)
    root.mainloop()
