# Robot Dog Servo Simulator

Interactive 3D simulator for a 12-servo quadruped (Boston Dynamics style).
Drag a slider or type an exact angle for any servo and watch that leg move in
the 3D view. Includes preset poses and a walk animation.

## Run

```pwsh
py robot_dog_sim.py
```

(Requires `matplotlib` and `numpy` — already installed on this machine.)

## The robot model

4 legs — **FL** (front-left), **FR** (front-right), **BL** (back-left),
**BR** (back-right) — each with 3 servos:

| Servo | What it does | Axis |
|-------|--------------|------|
| **Hip**   | yaws the leg in / out, parallel to the top of the body | vertical |
| **Thigh** | upper leg joint, pitches the leg up / down | horizontal |
| **Knee**  | lower leg joint, folds the shin | horizontal |

**Every motor at 90° = the legs point along the body (parallel to its sides)
and lie flat** — the rest position ("lays flat when all motors are 90").

Angle convention (all servos `0–180`, neutral `90`):
- **Hip**: `90` = neutral (leg along the body side); `>90` yaws the foot out, `<90` in.
- **Thigh**: `90` = straight out to the side; increasing pitches it up.
- **Knee**: `90` = shin in line with the thigh; increasing folds it under.

## Controls

- **Slider** (per servo) — drag to move that motor.
- **Text box** (per servo) — type an angle `0–180`, press **Enter**; the slider
  and 3D model jump to it. Slider and box always stay in sync.
- **Flat / Stand / Sit** — jump to a preset pose.
- **Walk ▶ / Stop ■** — animate a simple trot gait (diagonal legs together).
- Click-drag inside the 3D view to orbit the camera.

## Tune it to your real robot

Edit the constants at the top of `robot_dog_sim.py`:

```python
BODY_LENGTH = 18.0   # front-back
BODY_WIDTH  = 9.0    # left-right
L_HIP   = 2.0        # hip pivot -> thigh pivot
L_THIGH = 6.0        # upper leg length
L_SHIN  = 7.0        # lower leg length
```

Use whatever unit you like (mm is handy) — it only affects proportions.

If a joint moves the **wrong direction** for your build, flip the matching
sign in `leg_points()`:
- hip → negate `h`
- thigh → negate `t2`
- knee → negate `t3`

Adjust or add poses via `POSE_FLAT`, `POSE_STAND`, `POSE_SIT`, and the
`gait_pose()` function (each is 12 angles in the order
FL Hip/Thigh/Knee, FR…, BL…, BR…).
