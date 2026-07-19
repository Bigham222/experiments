# Microsoft To-Do Task Extractor (No API Required)
# This script extracts tasks by reading the Microsoft To-Do window content

param(
    [string]$OutputFile = "todos.json"
)

function Get-TodoTasks {
    Write-Host "Extracting Microsoft To-Do tasks..." -ForegroundColor Cyan
    
    # Method 1: Try to read from Microsoft To-Do's local database
    # Microsoft To-Do stores data in a SQLite database in AppData
    $appData = $env:LOCALAPPDATA
    $todoPath = "$appData\Packages\Microsoft.Todos_8wekyb3d8bbwe\LocalState"
    
    # Check if To-Do is installed
    if (-not (Test-Path $todoPath)) {
        Write-Host "Microsoft To-Do not found. Trying alternate methods..." -ForegroundColor Yellow
        return $null
    }
    
    # Method 2: Use UI Automation to scrape the To-Do window
    Write-Host "Attempting to read from Microsoft To-Do app..." -ForegroundColor Yellow
    Write-Host "Please make sure Microsoft To-Do is open and visible!" -ForegroundColor Red
    Start-Sleep -Seconds 2
    
    Add-Type -AssemblyName UIAutomationClient
    Add-Type -AssemblyName UIAutomationTypes
    
    try {
        # Find the To-Do window
        $todoWindows = Get-Process | Where-Object { $_.MainWindowTitle -like "*To Do*" -or $_.ProcessName -eq "ms-todo" }
        
        if ($todoWindows) {
            Write-Host "Found Microsoft To-Do window!" -ForegroundColor Green
            
            # Use clipboard method - copy from To-Do window
            Write-Host "`nTo extract tasks, please:" -ForegroundColor Cyan
            Write-Host "1. Open Microsoft To-Do" -ForegroundColor White
            Write-Host "2. Select your main task list" -ForegroundColor White
            Write-Host "3. Press Ctrl+A to select all tasks" -ForegroundColor White
            Write-Host "4. Press Ctrl+C to copy" -ForegroundColor White
            Write-Host "`nPress Enter when ready..." -ForegroundColor Yellow
            Read-Host
            
            # Get clipboard content
            $clipboardContent = Get-Clipboard
            
            if ($clipboardContent) {
                # Parse tasks from clipboard
                $tasks = @()
                $lines = $clipboardContent -split "`n"
                
                foreach ($line in $lines) {
                    $trimmed = $line.Trim()
                    # Filter out empty lines and To-Do metadata
                    if ($trimmed -and 
                        $trimmed -notlike "*My Day*" -and 
                        $trimmed -notlike "*Important*" -and 
                        $trimmed -notlike "*Planned*" -and 
                        $trimmed -notlike "*Assigned to*" -and
                        $trimmed -notlike "*Tasks*" -and
                        $trimmed.Length -gt 2) {
                        $tasks += $trimmed
                    }
                }
                
                return $tasks
            }
        } else {
            Write-Host "Microsoft To-Do is not running!" -ForegroundColor Red
            Write-Host "Please open Microsoft To-Do and try again." -ForegroundColor Yellow
        }
    } catch {
        Write-Host "Error accessing To-Do window: $_" -ForegroundColor Red
    }
    
    return $null
}

function Get-TodoTasksManual {
    Write-Host "`n=== Manual Task Entry ===" -ForegroundColor Cyan
    Write-Host "Enter your tasks (one per line). Press Enter twice when done:`n" -ForegroundColor Yellow
    
    $tasks = @()
    $emptyCount = 0
    
    while ($true) {
        $task = Read-Host "Task"
        
        if ([string]::IsNullOrWhiteSpace($task)) {
            $emptyCount++
            if ($emptyCount -ge 2) {
                break
            }
            continue
        }
        
        $emptyCount = 0
        $tasks += $task.Trim()
    }
    
    return $tasks
}

# Main execution
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Microsoft To-Do Task Extractor" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Try automatic extraction first
$tasks = Get-TodoTasks

# If automatic failed, offer manual entry
if (-not $tasks -or $tasks.Count -eq 0) {
    Write-Host "`nAutomatic extraction failed." -ForegroundColor Yellow
    $response = Read-Host "Would you like to enter tasks manually? (y/n)"
    
    if ($response -eq 'y' -or $response -eq 'Y') {
        $tasks = Get-TodoTasksManual
    } else {
        # Create a sample todos file
        Write-Host "Creating sample todos.json file..." -ForegroundColor Yellow
        $tasks = @(
            "Open Microsoft To-Do and copy your tasks",
            "Run this script again to extract them",
            "Or manually edit this todos.json file"
        )
    }
}

# Save to JSON
if ($tasks -and $tasks.Count -gt 0) {
    $jsonContent = $tasks | ConvertTo-Json
    $jsonContent | Out-File -FilePath $OutputFile -Encoding UTF8
    
    Write-Host "`n✓ Successfully saved $($tasks.Count) tasks to $OutputFile" -ForegroundColor Green
    Write-Host "`nTasks:" -ForegroundColor Cyan
    $tasks | ForEach-Object { Write-Host "  • $_" -ForegroundColor White }
} else {
    Write-Host "`n✗ No tasks extracted" -ForegroundColor Red
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Tip: Run this script periodically to keep your dashboard updated!" -ForegroundColor Yellow
Write-Host "Or add it to Task Scheduler to run automatically." -ForegroundColor Yellow
Write-Host "========================================`n" -ForegroundColor Cyan
