# Quick Setup Guide

## Step 1: Install Dependencies

```powershell
py -m pip install -r requirements.txt
```

## Step 2: Extract Your Microsoft To-Do Tasks

Run the PowerShell script to automatically extract your tasks:

```powershell
.\extract_todos.ps1
```

**Instructions:**
1. Make sure Microsoft To-Do is open
2. Select your main task list
3. Press Ctrl+A to select all tasks
4. Press Ctrl+C to copy
5. Press Enter when the script prompts you
6. Your tasks will be saved to `todos.json`

**Alternative:** Manually create `todos.json`:
```json
[
  "Your task 1",
  "Your task 2",
  "Your task 3"
]
```

## Step 3: Set Up Email Access

### Gmail:
1. Go to https://myaccount.google.com/security
2. Enable **2-Step Verification** (if not already enabled)
3. Search for "App passwords" in the search bar
4. Generate an app password for "Mail"
5. Save this 16-character password (no spaces)

### Outlook/Microsoft:
1. Go to https://account.microsoft.com/security
2. Click "Advanced security options"
3. Under "App passwords", create a new one
4. Save this password

**Important:** These are NOT your regular passwords! They're special app-specific passwords.

## Step 4: Run the Dashboard

```powershell
py jarvis_dashboard_fixed.py
```

## Step 5: Configure Settings

1. Click the ⚙ (settings) button in the top right
2. Enter your Gmail email and app password
3. Enter your Outlook email and app password
4. Verify YouTube tracker path (should auto-detect)
5. Click "Test Email Connections" to verify everything works
6. Click "Save Settings"

## Step 6: Update Todos Automatically (Optional)

To keep your To-Do list updated automatically, set up a scheduled task:

```powershell
# Create a scheduled task to run every 30 minutes
$action = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument "-File `"$PWD\extract_todos.ps1`""
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 30)
Register-ScheduledTask -Action $action -Trigger $trigger -TaskName "ExtractTodos" -Description "Extract Microsoft To-Do tasks"
```

## Troubleshooting

### Email shows "--"
- Click "Test Email Connections" in settings to see the exact error
- Make sure you're using App Passwords, not your regular password
- Check that IMAP is enabled in your email settings
- Verify 2FA is enabled on your account

### Gmail IMAP Settings:
1. Open Gmail on web
2. Click Settings (gear icon) → See all settings
3. Click "Forwarding and POP/IMAP"
4. Enable IMAP
5. Save changes

### Outlook IMAP Settings:
1. Go to Outlook.com settings
2. Click "Sync email"
3. Make sure IMAP is enabled

### To-Do script doesn't work?
Just manually copy your tasks into `todos.json`:
```json
["Task 1", "Task 2", "Task 3"]
```

## Daily Usage

The dashboard automatically:
- Refreshes all data every 5 minutes
- Shows countdown timer until next refresh
- You can manually refresh anytime with the ↻ button

To update your To-Do list:
- Run `.\extract_todos.ps1` anytime
- Or set up the scheduled task above
- Or manually edit `todos.json`

Enjoy your JARVIS dashboard! 🚀
