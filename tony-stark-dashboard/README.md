# J.A.R.V.I.S. Dashboard - Tony Stark Style

A sleek, futuristic dashboard that displays all your important information in one place - NO APIs REQUIRED (except for email IMAP which is built-in protocol).

## Features

- **Gmail Unread Count** - Shows unread emails via IMAP (no API key needed)
- **Outlook Unread Count** - Shows unread emails via IMAP (no API key needed)
- **YouTube Unwatched Videos** - Reads from your YouTube tracker JSON files
- **Weather** - Scraped from wttr.in (no API key needed)
- **Trending Headlines** - Scraped from Google News (no API key needed)
- **Microsoft To-Do** - Manual integration via JSON file
- **Auto-refresh** - Updates every 5 minutes automatically
- **Tony Stark Aesthetic** - Dark blue/cyan color scheme with clean panels

## Setup

### 1. Install Dependencies

```powershell
py -m pip install -r requirements.txt
```

### 2. Configure Email Access

For Gmail:
1. Go to your Google Account settings
2. Enable 2-Step Verification
3. Go to "App Passwords" (search for it in settings)
4. Generate an app password for "Mail"
5. Save this password for the dashboard settings

For Outlook:
1. Go to account.microsoft.com
2. Go to Security > Advanced security options
3. Create an app password
4. Save this password for the dashboard settings

### 3. Run the Dashboard

```powershell
py jarvis_dashboard.py
```

### 4. Configure Settings

Click the ⚙ (settings) button in the top right and enter:
- Gmail email and app password
- Outlook email and app password
- YouTube tracker data directory (defaults to your existing tracker)

## Microsoft To-Do Integration

Microsoft To-Do stores data in an encrypted format, so direct access isn't possible without APIs. Instead:

### Option 1: Manual JSON File
Create a `todos.json` file in the dashboard directory with this format:

```json
[
  "Task 1: Complete project documentation",
  "Task 2: Review pull requests",
  "Task 3: Schedule team meeting",
  "Task 4: Update deployment pipeline"
]
```

The dashboard will automatically read from this file.

### Option 2: Export Script (future enhancement)
You could create a PowerShell script to export your todos periodically.

## Features Breakdown

### No APIs Needed!

- **Email (Gmail/Outlook)**: Uses standard IMAP protocol (built into email services)
- **Weather**: Scrapes wttr.in (free weather service designed for terminal use)
- **Headlines**: Scrapes Google News homepage
- **YouTube**: Reads directly from your existing YouTube tracker's JSON files
- **To-Do**: Manual JSON file (or could be enhanced with PowerShell automation)

### Dashboard Layout

```
┌─────────────────────────────────────────────────────┐
│  J.A.R.V.I.S.              [Time]  [↻] [⚙]          │
├─────────────────────────────────────────────────────┤
│  ┌─────────┐  ┌──────────┐  ┌───────────────┐      │
│  │ GMAIL   │  │ OUTLOOK  │  │   YOUTUBE     │      │
│  │   42    │  │    15    │  │      8        │      │
│  │ unread  │  │  unread  │  │  unwatched    │      │
│  └─────────┘  └──────────┘  └───────────────┘      │
│                                                      │
│  ┌────────────────────┐  ┌────────────────────┐    │
│  │ WEATHER            │  │ MICROSOFT TO-DO    │    │
│  │ Location: 72°F     │  │ • Task 1           │    │
│  │ Clear              │  │ • Task 2           │    │
│  └────────────────────┘  └────────────────────┘    │
│                                                      │
│  ┌──────────────────────────────────────────────┐  │
│  │ TRENDING HEADLINES                           │  │
│  │ 1. Breaking news story...                    │  │
│  │ 2. Technology update...                      │  │
│  └──────────────────────────────────────────────┘  │
│                                                      │
│ System Online          Next refresh: 4:35           │
└─────────────────────────────────────────────────────┘
```

## Color Scheme

- Background: Dark blue (#0a0e27)
- Panels: Darker blue (#1a2332)
- Accent: Cyan (#00d9ff)
- Secondary: Light blue (#00a8cc)
- Font: Orbitron (headings), Courier (content)

## Auto-Refresh

The dashboard automatically refreshes all data every 5 minutes. You can also manually refresh by clicking the ↻ button.

## Troubleshooting

### Gmail/Outlook shows "--"
- Make sure you're using App Passwords, not your regular password
- Verify 2FA is enabled on your account
- Check that IMAP is enabled in your email settings

### YouTube count shows 0
- Verify the YouTube tracker data path in settings
- Make sure the `channels_config.json` file exists
- Run your YouTube tracker at least once to generate data

### Weather not showing
- Check your internet connection
- wttr.in might be temporarily unavailable

### Headlines not showing
- Check your internet connection
- Google News HTML structure might have changed (would need code update)

## Future Enhancements

Possible additions without using APIs:
- Stock prices (via web scraping)
- Calendar events (via local Outlook data or ICS files)
- System stats (CPU, RAM, disk usage)
- Network speed monitor
- Cryptocurrency prices (via web scraping)
- Local weather forecast (more detailed)

## Integration with Other Projects

The dashboard is designed to integrate seamlessly with your YouTube tracker. Just point it to the data directory and it automatically reads the unwatched count.

You can easily extend this to read from other JSON data sources you might have.
