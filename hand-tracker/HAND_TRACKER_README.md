# Hand Tracker

Two hand tracking programs using your PC's camera.

## Installation

Install the required dependencies:

```bash
py -m pip install -r requirements_hand_tracker.txt
```

## Version 1: Simple Hand Tracker (RECOMMENDED)

**File:** `hand_tracker_simple.py`

Uses color-based detection to find hands. Works immediately without downloading ML models.

### Features
- Real-time hand detection using skin color
- Shows hand contour, bounding box, and center position
- Displays hand coordinates (x, y) and size
- FPS counter
- Mirror view
- Optional mask view to see detection

### Usage

```bash
py hand_tracker_simple.py
```

### Controls
- **'q'**: Quit
- **'m'**: Toggle mask view (shows skin detection)

### What It Shows
- Green outline: Hand contour
- Blue outline: Convex hull (hand shape)
- Yellow rectangle: Bounding box
- Red circle: Hand center point
- Position coordinates and size on screen

## Version 2: Advanced Hand Tracker

**File:** `hand_tracker.py`

Uses MediaPipe AI for detailed hand landmark detection.

**Note:** Requires downloading the MediaPipe hand model file first (not included).

### Features
- Tracks up to 2 hands with 21 landmarks each
- Identifies left vs right hand
- Tracks individual fingers
- Shows skeleton overlay

### Usage

```bash
py hand_tracker.py
```

## Troubleshooting

- **Camera not opening**: Make sure no other application is using your camera
- **Hand not detected**: Ensure good lighting and hold hand against contrasting background
- **Color detection issues**: Press 'm' to see the mask view and adjust lighting
