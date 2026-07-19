@echo off
REM Launcher for Task Scheduler — uses hardcoded paths so the task works
REM even when the system PATH doesn't include Python or ffmpeg.

SET PYTHON=C:\Users\austi\AppData\Local\Programs\Python\Python312\python.exe
SET FFMPEG_DIR=C:\Users\austi\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.2-full_build\bin

SET PATH=%FFMPEG_DIR%;C:\Users\austi\AppData\Local\Programs\Python\Python312;%PATH%

cd /d "C:\Users\austi\Desktop\instagram-automation"

REM Run the script and capture all output to debug.log for troubleshooting
"%PYTHON%" "C:\Users\austi\Desktop\instagram-automation\runner.py" >> "C:\Users\austi\Desktop\instagram-automation\logs\debug.log" 2>&1
