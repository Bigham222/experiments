#!/usr/bin/env python3
"""
Windows Task Scheduler helper.

Creates / overwrites a Task Scheduler task called 'InstagramStoryRecorder'
that wakes the PC from sleep and runs runner.py at the next scheduled time.

Called automatically by runner.py after each session.
Can also be run standalone to create the initial task:
    python scheduler.py
"""

import os
import subprocess
import sys
import tempfile
import random
from datetime import datetime, timedelta
from pathlib import Path

TASK_NAME  = "InstagramStoryRecorder"
BASE_DIR   = Path(__file__).parent.resolve()
RUNNER     = BASE_DIR / "runner.py"


def _find_pythonw() -> Path:
    """Prefer pythonw.exe (no console window) over python.exe."""
    exe = Path(sys.executable)
    pythonw = exe.parent / "pythonw.exe"
    return pythonw if pythonw.exists() else exe


LAUNCHER = BASE_DIR / "run.bat"


def _build_xml(run_at: datetime) -> str:
    """
    Generate a DAILY recurring Task Scheduler XML with WakeToRun enabled.
    The task fires every night at run_at's time — no rescheduling needed.
    """
    start = run_at.strftime("%Y-%m-%dT%H:%M:%S")
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.4" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Records Instagram stories automatically every night.</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>{start}</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay>
        <DaysInterval>1</DaysInterval>
      </ScheduleByDay>
    </CalendarTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <WakeToRun>true</WakeToRun>
    <ExecutionTimeLimit>PT5H</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>cmd.exe</Command>
      <Arguments>/c "{LAUNCHER}"</Arguments>
      <WorkingDirectory>{BASE_DIR}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>"""


def _next_window_time(start_hour: int, end_hour: int) -> datetime:
    """
    Return a random datetime within [start_hour, end_hour) for tonight.
    If that window has already passed tonight, schedule for tomorrow night instead.
    """
    now = datetime.now()
    window_seconds = (end_hour - start_hour) * 3600
    offset = timedelta(seconds=random.uniform(0, window_seconds))

    tonight_start = now.replace(hour=start_hour, minute=0, second=0, microsecond=0)
    candidate = tonight_start + offset

    # If the candidate is in the past (or within the next 10 min), push to tomorrow
    if candidate < now + timedelta(minutes=10):
        candidate += timedelta(days=1)

    return candidate


def _task_exists() -> bool:
    """Return True if the Task Scheduler task already exists."""
    return subprocess.run(
        ["schtasks", "/Query", "/TN", TASK_NAME],
        capture_output=True,
    ).returncode == 0


def _create_task_xml(run_at: datetime) -> bool:
    """Create the task from XML (first-time setup only)."""
    xml = _build_xml(run_at)
    tmp = tempfile.NamedTemporaryFile(suffix=".xml", delete=False)
    tmp.write(xml.encode("utf-16"))
    tmp.close()
    try:
        result = subprocess.run(
            ["schtasks", "/Create", "/TN", TASK_NAME, "/XML", tmp.name, "/F"],
            capture_output=True, text=True,
        )
        return result.returncode == 0
    finally:
        os.unlink(tmp.name)


def _update_task_time(run_at: datetime) -> bool:
    """
    Update only the trigger time using PowerShell's Set-ScheduledTask.
    This preserves stored credentials — schtasks /Change requires the password
    to be re-entered, but Set-ScheduledTask with -Trigger only does not.
    """
    iso = run_at.strftime("%Y-%m-%dT%H:%M:%S")
    ps_cmd = (
        f'$t = New-ScheduledTaskTrigger -Once -At "{iso}"; '
        f'Set-ScheduledTask -TaskName "{TASK_NAME}" -Trigger $t'
    )
    result = subprocess.run(
        ["powershell", "-Command", ps_cmd],
        capture_output=True, text=True,
    )
    return result.returncode == 0


def schedule_next_run(config: dict) -> datetime:
    """
    Pick a random time within the configured nightly window and schedule it.
    - First run: creates the task from XML, then the user sets credentials once via GUI.
    - All subsequent runs: updates only the trigger time, preserving stored credentials.
    """
    start_h = config.get("run_window_start_hour", 1)
    end_h   = config.get("run_window_end_hour",   5)
    run_at  = _next_window_time(start_h, end_h)

    if _task_exists():
        # Update trigger time only — credentials from GUI are preserved
        ok = _update_task_time(run_at)
    else:
        # First-time setup — remind user to set credentials in Task Scheduler GUI
        ok = _create_task_xml(run_at)
        if ok:
            print("\nFirst-time setup: open Task Scheduler as admin, find")
            print(f"'{TASK_NAME}', Properties → General → 'Run whether user")
            print("is logged on or not', enter your Windows password, OK.")
            print("You only need to do this once.")

    if ok:
        print(f"Next run scheduled for: {run_at.strftime('%Y-%m-%d %H:%M:%S')}")
    else:
        print("WARNING: Failed to update the scheduled task.")

    return run_at


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Schedule the Instagram story recorder.")
    parser.add_argument(
        "--at",
        metavar="HH:MM",
        help="Schedule a one-off run at a specific time today (e.g. --at 09:30). "
             "Useful for testing. Omit to use the normal nightly window.",
    )
    args = parser.parse_args()

    config_path = BASE_DIR / "config.json"
    with open(config_path, encoding="utf-8") as f:
        config = json.load(f)

    if args.at:
        # Schedule for a specific time today (always recreate from XML — InteractiveToken has no credentials to preserve)
        hour, minute = map(int, args.at.split(":"))
        run_at = datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0)
        if run_at < datetime.now() + timedelta(minutes=1):
            print(f"ERROR: {args.at} is in the past (or less than 1 minute away). Pick a future time.")
            sys.exit(1)
        subprocess.run(["schtasks", "/Delete", "/TN", TASK_NAME, "/F"], capture_output=True)
        ok = _create_task_xml(run_at)
        if ok:
            print(f"Test run scheduled for: {run_at.strftime('%H:%M')} today")
            print("Close the lid and come back after that time.")
        else:
            print("ERROR: could not schedule the task.")
    else:
        # Normal nightly window
        run_at = schedule_next_run(config)
        start_h = config.get("run_window_start_hour", 1)
        end_h   = config.get("run_window_end_hour",   5)
        print(f"\nTask '{TASK_NAME}' created in Windows Task Scheduler.")
        print(f"Runs nightly between {start_h}:00am and {end_h}:00am.")
        print(f"Next run: {run_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print("\nMake sure 'Wake timers' are enabled in your Power Plan:")
        print("  Control Panel > Power Options > Change plan settings")
        print("  > Change advanced power settings > Sleep > Allow wake timers > Enable")
