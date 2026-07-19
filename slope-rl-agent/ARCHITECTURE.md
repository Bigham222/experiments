# Architecture Overview

## System Design

The Slope RL Agent uses a modular architecture with clear separation between environment interaction, learning algorithm, and utility functions.

```
┌─────────────────────────────────────────────────────────┐
│                     Training Loop                       │
│                      (train.py)                         │
└──────────────┬──────────────────────────┬───────────────┘
               │                          │
               ▼                          ▼
    ┌──────────────────┐      ┌──────────────────┐
    │  Slope Environment│      │   DQN Agent      │
    │  (slope_env.py)  │      │ (dqn_agent.py)   │
    └──────────────────┘      └──────────────────┘
               │                          │
      ┌────────┼────────┐                │
      ▼        ▼        ▼                ▼
   ┌─────┐ ┌─────┐ ┌──────┐    ┌────────────────┐
   │Screen│ │Ctrl │ │Score │    │  DQN Network   │
   │Captur│ │     │ │Reader│    │  + Replay      │
   └─────┘ └─────┘ └──────┘    │    Buffer      │
                                └────────────────┘
```

## Components

### 1. Environment (`environment/slope_env.py`)

**Purpose**: Wraps the browser game as a Gymnasium environment

**Key Features**:
- Screen capture at 30 FPS
- Frame stacking (4 frames) for temporal information
- Action space: Discrete(3) - nothing, left, right
- Observation space: Box(4, 84, 84) - 4 grayscale frames
- Reward shaping based on score and survival

**Reward Function**:
```python
reward = score_delta * 0.1        # Progress reward
        + 0.01                    # Survival reward
        - 10.0 (if died)         # Death penalty
        + 5.0 (milestone bonus)  # Every 100 points
```

**Episode Termination**:
- Score hasn't increased for 60 steps (~2 seconds)
- Maximum 1000 steps reached

### 2. DQN Agent (`agent/dqn_agent.py`)

**Purpose**: Deep Q-Learning agent with experience replay

**Network Architecture**:
```
Input: (4, 84, 84) stacked frames
    ↓
Conv2d(4→32, kernel=8, stride=4) + ReLU
    ↓
Conv2d(32→64, kernel=4, stride=2) + ReLU
    ↓
Conv2d(64→64, kernel=3, stride=1) + ReLU
    ↓
Flatten → Linear(→512) + ReLU
    ↓
Linear(512→3) → Q-values for 3 actions
```

**Key Features**:
- **Experience Replay**: 50k transition buffer
- **Target Network**: Updated every 1000 steps
- **Epsilon-Greedy**: Decays from 1.0 → 0.05
- **Loss**: Smooth L1 (Huber loss)
- **Optimizer**: Adam with lr=1e-4

**Training Step**:
1. Sample batch of 32 transitions
2. Compute current Q-values from policy network
3. Compute target Q-values from target network
4. Minimize temporal difference error
5. Update target network periodically

### 3. Screen Capture (`utils/screen_capture.py`)

**Purpose**: Capture and preprocess game frames

**Pipeline**:
```
Raw screen (RGB) → Grayscale → Resize (84x84) → Normalize [0,1]
```

**Features**:
- Configurable capture region
- MSS for fast screen capture (30+ FPS)
- Automatic cleanup

### 4. Controller (`utils/controller.py`)

**Purpose**: Send keyboard inputs to the game

**Features**:
- PyDirectInput for reliable key simulation
- Action mapping: 0=nothing, 1=left, 2=right
- Key release management

### 5. Score Reader (`utils/score_reader.py`)

**Purpose**: Extract score from screen using OCR

**Pipeline**:
```
Frame → Crop to score region → Grayscale → Threshold → EasyOCR → Parse digits
```

**Features**:
- EasyOCR for robust text detection
- Preprocessing for better accuracy
- Falls back to last known score if OCR fails

## Data Flow

### Training Episode

```
1. Reset Environment
   └─> Capture initial frame
   └─> Stack 4 identical frames
   └─> Return initial state

2. For each step:
   ├─> Agent selects action (epsilon-greedy)
   ├─> Controller executes action (A/D key)
   ├─> Capture new frame
   ├─> Update frame stack
   ├─> OCR reads score
   ├─> Calculate reward
   ├─> Store transition in replay buffer
   ├─> Sample batch and train
   └─> Update target network (every 1000 steps)

3. Episode ends when:
   ├─> Score stops increasing (60 steps)
   └─> Max steps reached (1000)

4. Log metrics to TensorBoard
5. Save checkpoint (every 50 episodes)
```

## Hyperparameters

### Network
- **Input**: 4 × 84 × 84 grayscale frames
- **Conv layers**: 3 layers with increasing depth
- **FC layers**: 512 hidden units
- **Output**: 3 Q-values

### Training
- **Learning rate**: 1e-4
- **Batch size**: 32
- **Gamma (discount)**: 0.99
- **Replay buffer**: 50,000 transitions
- **Target update**: Every 1,000 steps

### Exploration
- **Initial epsilon**: 1.0 (100% random)
- **Final epsilon**: 0.05 (5% random)
- **Decay rate**: 0.995 per episode
- **Reaches 0.1 at**: ~460 episodes

### Environment
- **Frame stack**: 4 frames
- **Frame size**: 84 × 84 pixels
- **Action repeat**: 1 (no frame skip)
- **Max episode length**: 1000 steps

## Performance Considerations

### Speed Optimizations
1. **Screen Capture**: MSS is ~10x faster than PIL
2. **Frame Preprocessing**: OpenCV for fast resize/convert
3. **Batch Processing**: Train on batches, not single transitions
4. **GPU Acceleration**: Use CUDA for network inference/training

### Memory Usage
- **Replay Buffer**: ~1.5 GB (50k × 84 × 84 × 4 × 4 bytes)
- **Networks**: ~2 MB per network (6 MB total with optimizer)
- **Peak Usage**: ~2-3 GB during training

### Training Time
- **CPU**: 2-5 FPS → 5-10 hours for 1000 episodes
- **GPU**: 10-20 FPS → 2-4 hours for 1000 episodes

## Extension Points

### Easy Modifications
1. **Change reward function** in `slope_env.py::_calculate_reward()`
2. **Adjust hyperparameters** in `train.py`
3. **Modify network architecture** in `dqn_agent.py::DQNNetwork`

### Advanced Modifications
1. **Switch to PPO**: Replace DQN with policy gradient method
2. **Add curriculum learning**: Start with slower game speed
3. **Use frame skip**: Process every Nth frame only
4. **Multi-agent training**: Train population simultaneously
5. **Imitation learning**: Pre-train on human demonstrations

## Debugging Tips

### Verify Components
```python
# Test screen capture
from utils.screen_capture import ScreenCapture
cap = ScreenCapture()
frame = cap.capture_frame()
import matplotlib.pyplot as plt
plt.imshow(frame, cmap='gray')
plt.show()

# Test controller
from utils.controller import GameController
ctrl = GameController()
ctrl.perform_action(1)  # Press left

# Test score reader
from utils.score_reader import ScoreReader
reader = ScoreReader()
score = reader.extract_score(frame)
print(f"Score: {score}")
```

### Monitor Training
1. Watch TensorBoard for learning curves
2. Check that epsilon is decaying
3. Verify replay buffer is filling up
4. Ensure scores are increasing over time

### Common Issues
- **Agent always does same action**: Check exploration rate
- **No learning progress**: Verify reward function
- **Score not detected**: Adjust score_region
- **Keys not working**: Run as admin on Windows

## References

1. **DQN Paper**: Mnih et al. (2015) - "Human-level control through deep reinforcement learning"
2. **Atari Preprocessing**: Machado et al. (2018) - "Revisiting the Arcade Learning Environment"
3. **Gymnasium**: OpenAI's RL environment framework
4. **PyTorch**: Deep learning framework
