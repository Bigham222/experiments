"""
Robot Dog Servo Simulator
--------------------------
Interactive 3D visualizer for a 12-servo quadruped (Boston Dynamics style).

Layout of the robot:
  4 legs (FL, FR, BL, BR), each with 3 servos:
    Hip   : yaws the leg in/out (parallel to the top of the body)
    Thigh : upper leg joint, moves in a vertical plane
    Knee  : lower leg joint, moves in a vertical plane

Controls:
  - Every servo has a SLIDER and a TEXT BOX. Drag the slider, or type an
    angle (0-180) into the box and press Enter -- the leg in the 3D view
    moves to that position and the two controls stay in sync.
  - Preset buttons (Flat / Stand / Sit) and a Walk animation let you run
    through motions.
  - With every motor at 90 deg the legs point along the body (parallel to
    its sides) and lie flat -- the robot's rest/flat position.

Run:
    py robot_dog_sim.py

Match it to your real robot by editing the BODY_* and L_* constants below.
If a joint moves the "wrong" way for your build, flip the relevant sign in
leg_points() (noted inline).
"""

import sys
import math

import matplotlib
if "--test" in sys.argv:
    matplotlib.use("Agg")  # headless smoke-test: no window, just validate

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, TextBox
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# ---------------------------------------------------------------------------
# Robot dimensions  (any consistent unit -- set these to your robot, e.g. mm)
# ---------------------------------------------------------------------------
BODY_LENGTH = 18.0   # along X (front <-> back)
BODY_WIDTH  = 9.0    # along Y (left <-> right)
BODY_THICK  = 2.0    # visual slab thickness (Z), cosmetic only

L_HIP   = 2.0        # sideways offset from hip pivot to thigh pivot
L_THIGH = 6.0        # thigh / upper leg length
L_SHIN  = 7.0        # shin / lower leg length

HALF_L = BODY_LENGTH / 2.0
HALF_W = BODY_WIDTH / 2.0
REACH  = L_HIP + L_THIGH + L_SHIN

# Leg mount points (top corners of the body) + outward side sign + color.
# sy = outward side (+1 left, -1 right); fx = rest heading (+1 front, -1 rear).
LEGS = {
    "FL": {"mount": ( HALF_L,  HALF_W, 0.0), "sy": +1, "fx": +1, "color": "#d62728"},
    "FR": {"mount": ( HALF_L, -HALF_W, 0.0), "sy": -1, "fx": +1, "color": "#1f77b4"},
    "BL": {"mount": (-HALF_L,  HALF_W, 0.0), "sy": +1, "fx": -1, "color": "#2ca02c"},
    "BR": {"mount": (-HALF_L, -HALF_W, 0.0), "sy": -1, "fx": -1, "color": "#ff7f0e"},
}
LEG_ORDER = ["FL", "FR", "BL", "BR"]
JOINTS = ["Hip", "Thigh", "Knee"]


# ---------------------------------------------------------------------------
# Forward kinematics for a single leg
# ---------------------------------------------------------------------------
def leg_points(theta1, theta2, theta3, mount, sy, fx):
    """Return joint points [hip, thigh_pivot, knee, foot] in the body frame.

    Body frame: X = forward, Y = left, Z = up. Angles in degrees, neutral 90.
      theta1 Hip  : 90 = neutral (leg points along the body, parallel to the
                    side). >90 yaws the foot outward; <90 inward.
      theta2 Thigh: 90 = thigh horizontal (straight out to the side);
                    increasing pitches the thigh upward.
      theta3 Knee : 90 = shin in line with the thigh;
                    increasing folds the shin further down / inward.

    To reverse a joint on your robot, negate the matching term:
      hip     -> flip sign of `h`
      thigh   -> flip sign of `t2`
      knee    -> flip sign of `t3`
    """
    h  = math.radians(theta1 - 90.0)
    t2 = math.radians(90.0 - theta2)  # thigh flipped: >90 pitches upward
    t3 = math.radians(theta3 - 90.0)

    # At rest (hip 90) the leg points along the body's long axis, parallel to
    # the side: +X for front legs, -X for rear legs (fx). The hip yaws this
    # heading in the horizontal plane (parallel to the top): >90 kicks the foot
    # outward (away from the body), <90 inward. The thigh/knee then pitch the
    # leg down within that vertical plane.
    heading = np.array([fx * math.cos(h), sy * math.sin(h), 0.0])
    side = np.array([0.0, sy, 0.0])   # hip link offsets the leg out to the side
    down = np.array([0.0, 0.0, -1.0])

    O = np.array(mount, dtype=float)
    P1 = O + L_HIP * side
    thigh_dir = math.cos(t2) * heading + math.sin(t2) * down
    P2 = P1 + L_THIGH * thigh_dir
    shin_dir = math.cos(t2 + t3) * heading + math.sin(t2 + t3) * down
    P3 = P2 + L_SHIN * shin_dir
    return np.array([O, P1, P2, P3])


def clamp(v, lo=0.0, hi=180.0):
    return max(lo, min(hi, v))


# ---------------------------------------------------------------------------
# Poses (12 angles, servo order is leg-major: FL Hip/Thigh/Knee, FR ..., ...)
# ---------------------------------------------------------------------------
def _flatten(d):
    return [float(d[leg][j]) for leg in LEG_ORDER for j in range(3)]


POSE_FLAT  = _flatten({l: [90, 90, 90] for l in LEG_ORDER})
POSE_STAND = _flatten({l: [90, 50, 150] for l in LEG_ORDER})
POSE_SIT   = _flatten({"FL": [90, 60, 140], "FR": [90, 60, 140],
                       "BL": [90, 12, 165], "BR": [90, 12, 165]})


def gait_pose(phase):
    """A simple trot: diagonal pairs (FL+BR / FR+BL) move together."""
    d = {}
    for leg in LEG_ORDER:
        ph = phase + (0.5 if leg in ("FR", "BL") else 0.0)
        s = math.sin(2 * math.pi * ph)
        c = math.cos(2 * math.pi * ph)
        lift = max(0.0, c)               # foot in the air during the swing half
        hip = 90 + 18 * s                # swing forward / back (90 = neutral)
        thigh = 50 + 22 * lift           # lift the whole leg
        knee = 150 - 30 * lift           # tuck the foot up
        d[leg] = [hip, thigh, knee]
    return _flatten(d)


# ---------------------------------------------------------------------------
# Blit manager: redraw only the moving artists, keep everything else cached
# ---------------------------------------------------------------------------
class _BlitManager:
    def __init__(self, canvas, artists):
        self.canvas = canvas
        self.fig = canvas.figure
        self._bg = None
        self._artists = []
        for a in artists:
            self.add_artist(a)
        canvas.mpl_connect("draw_event", self._on_draw)

    def add_artist(self, art):
        art.set_animated(True)
        self._artists.append(art)

    def _on_draw(self, event):
        # After every full draw (startup, resize, 3D rotate, presets): cache the
        # static background, then paint the animated artists on top of it.
        self._bg = self.canvas.copy_from_bbox(self.fig.bbox)
        self._draw_animated()

    def _draw_animated(self):
        for art in self._artists:
            try:
                self.fig.draw_artist(art)
            except Exception:
                pass

    def update(self):
        cv = self.canvas
        if self._bg is None:
            cv.draw_idle()          # no cache yet -> establish one via full draw
            return
        try:
            cv.restore_region(self._bg)
            self._draw_animated()
            cv.blit(self.fig.bbox)
            cv.flush_events()
        except Exception:
            cv.draw_idle()          # fall back if the backend can't blit


# ---------------------------------------------------------------------------
# Simulator UI
# ---------------------------------------------------------------------------
class RobotDogSim:
    def __init__(self):
        self.angles = {leg: [90.0, 90.0, 90.0] for leg in LEG_ORDER}
        self.servo_index = [(LEG_ORDER[i // 3], i % 3) for i in range(12)]
        self._suppress = False
        self._slider_dragged = False

        self.fig = plt.figure(figsize=(15, 9))
        self.fig.suptitle("Robot Dog Servo Simulator", fontsize=14, fontweight="bold")

        self.ax = self.fig.add_axes([0.02, 0.10, 0.55, 0.82], projection="3d")
        self._init_3d()

        self._build_controls()
        self._build_buttons()

        # Fast rendering via blitting on interactive backends: only the leg lines
        # and slider fills/handles are repainted per update, everything else (3D
        # grid, body, labels, text boxes) stays cached. Disabled on the headless
        # "agg" backend (used by --test), which just draws normally.
        self.bm = None
        if matplotlib.get_backend().lower() != "agg":
            animated = list(self.leg_lines.values())
            for s in self.sliders:
                s.drawon = False           # don't force a full redraw per tick
                animated.append(s.poly)
                handle = getattr(s, "_handle", None)
                if handle is not None:
                    animated.append(handle)
            self.bm = _BlitManager(self.fig.canvas, animated)
            self.fig.canvas.mpl_connect("button_release_event", self._on_release)

        # Walk animation timer.
        self.walking = False
        self.phase = 0.0
        self.timer = self.fig.canvas.new_timer(interval=40)
        self.timer.add_callback(self._on_walk_tick)

        self._recompute_lines()
        self.fig.canvas.draw_idle()

    # ----- 3D scene -----
    def _init_3d(self):
        ax = self.ax
        self._draw_body()

        self.leg_lines = {}
        for leg in LEG_ORDER:
            info = LEGS[leg]
            t1, t2, t3 = self.angles[leg]
            pts = leg_points(t1, t2, t3, info["mount"], info["sy"], info["fx"])
            line, = ax.plot(pts[:, 0], pts[:, 1], pts[:, 2],
                            "-o", lw=3, ms=5, color=info["color"], label=leg)
            self.leg_lines[leg] = line
            mx, my, mz = info["mount"]
            ax.text(mx, my, mz + 1.2, leg, fontsize=9, fontweight="bold")

        R = HALF_L + REACH
        ax.set_xlim(-R, R)
        ax.set_ylim(-R, R)
        ax.set_zlim(-REACH * 1.05, REACH * 0.4)
        ax.set_box_aspect((2 * R, 2 * R, REACH * 1.45))
        ax.set_xlabel("X  (forward)")
        ax.set_ylabel("Y  (left)")
        ax.set_zlabel("Z  (up)")
        ax.view_init(elev=22, azim=-60)
        ax.legend(loc="upper right", fontsize=8)

    def _draw_body(self):
        x0, x1 = -HALF_L, HALF_L
        y0, y1 = -HALF_W, HALF_W
        z0, z1 = -BODY_THICK / 2, BODY_THICK / 2
        c = [[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
             [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]]
        faces = [[c[0], c[1], c[2], c[3]], [c[4], c[5], c[6], c[7]],
                 [c[0], c[1], c[5], c[4]], [c[2], c[3], c[7], c[6]],
                 [c[1], c[2], c[6], c[5]], [c[0], c[3], c[7], c[4]]]
        box = Poly3DCollection(faces, facecolor="#7fbf7f",
                               edgecolor="#3a7a3a", alpha=0.6)
        self.ax.add_collection3d(box)

    # ----- control widgets -----
    def _build_controls(self):
        self.sliders = []
        self.textboxes = []
        top, bottom = 0.90, 0.16
        n = 12
        step = (top - bottom) / n
        for i in range(n):
            leg, j = self.servo_index[i]
            y = top - (i + 1) * step + 0.012
            self.fig.text(0.60, y + 0.006, f"{leg} {JOINTS[j]}",
                          fontsize=9, ha="left", va="center")

            s_ax = self.fig.add_axes([0.70, y, 0.18, 0.022])
            slider = Slider(s_ax, "", 0, 180, valinit=90, valstep=1,
                            color=LEGS[leg]["color"])
            slider.valtext.set_visible(False)
            slider.on_changed(lambda val, idx=i: self._on_slider(idx, val))
            self.sliders.append(slider)

            t_ax = self.fig.add_axes([0.905, y - 0.004, 0.05, 0.03])
            tb = TextBox(t_ax, "", initial="90")
            tb.on_submit(lambda text, idx=i: self._on_text(idx, text))
            self.textboxes.append(tb)

        self.fig.text(0.70, 0.935, "drag the slider  or  type an angle (0-180) + Enter",
                      fontsize=8, style="italic", color="#555555")

    def _build_buttons(self):
        specs = [("Flat", POSE_FLAT), ("Stand", POSE_STAND), ("Sit", POSE_SIT)]
        self._preset_buttons = []
        x = 0.06
        for name, pose in specs:
            b_ax = self.fig.add_axes([x, 0.03, 0.09, 0.045])
            btn = Button(b_ax, name)
            btn.on_clicked(lambda e, p=pose: self.set_pose(p))
            self._preset_buttons.append(btn)
            x += 0.10
        b_ax = self.fig.add_axes([x, 0.03, 0.09, 0.045])
        self.btn_walk = Button(b_ax, "Walk \u25B6")
        self.btn_walk.on_clicked(self._toggle_walk)

    # ----- update plumbing (keeps slider + text box + model in sync) -----
    def _recompute_lines(self):
        for leg in LEG_ORDER:
            t1, t2, t3 = self.angles[leg]
            pts = leg_points(t1, t2, t3, LEGS[leg]["mount"], LEGS[leg]["sy"], LEGS[leg]["fx"])
            self.leg_lines[leg].set_data_3d(pts[:, 0], pts[:, 1], pts[:, 2])

    def update_pose(self):
        """Fast redraw: blit the moving artists if possible, else full draw."""
        self._recompute_lines()
        if self.bm is not None:
            self.bm.update()
        else:
            self.fig.canvas.draw_idle()

    def _on_slider(self, i, val):
        if self._suppress:
            return
        leg, j = self.servo_index[i]
        self.angles[leg][j] = clamp(val)
        self._slider_dragged = True     # sync this text box on mouse release
        self.update_pose()              # blit: leg lines + slider fill only

    def _on_text(self, i, text):
        if self._suppress:
            return
        leg, j = self.servo_index[i]
        try:
            val = clamp(float(text))
        except ValueError:
            self._suppress = True
            self.textboxes[i].set_val(f"{self.angles[leg][j]:.0f}")
            self._suppress = False
            return
        self.angles[leg][j] = val
        self._suppress = True
        self.sliders[i].set_val(val)    # move the slider to match
        self.textboxes[i].set_val(f"{val:.0f}")
        self._suppress = False
        self._recompute_lines()
        self.fig.canvas.draw_idle()     # typing already forces a draw; refresh all

    def set_pose(self, pose):
        self._suppress = True
        for i, val in enumerate(pose):
            leg, j = self.servo_index[i]
            v = clamp(val)
            self.angles[leg][j] = v
            self.sliders[i].set_val(v)
            self.textboxes[i].set_val(f"{v:.0f}")
        self._suppress = False
        self._recompute_lines()
        self.fig.canvas.draw_idle()     # presets are rare -> full draw + recache

    def _sync_textboxes(self):
        self._suppress = True
        for i in range(12):
            leg, j = self.servo_index[i]
            self.textboxes[i].set_val(f"{self.angles[leg][j]:.0f}")
        self._suppress = False

    def _on_release(self, event):
        # Text boxes aren't updated live mid-drag (that would force a full redraw
        # each tick); catch them up once the drag ends.
        if self._slider_dragged:
            self._slider_dragged = False
            self._sync_textboxes()
            self.fig.canvas.draw_idle()

    # ----- walk animation -----
    def _toggle_walk(self, event):
        if self.walking:
            self.timer.stop()
            self.walking = False
            self.btn_walk.label.set_text("Walk \u25B6")
            self._sync_textboxes()          # catch the numbers up to the pose
            self.fig.canvas.draw_idle()
        else:
            self.walking = True
            self.timer.start()
            self.btn_walk.label.set_text("Stop \u25A0")

    def _walk_set(self, pose):
        # Fast per-frame update: move the model + slider fills, then blit. Text
        # boxes are left alone until the walk stops (avoids 12 full redraws/frame).
        self._suppress = True
        for i, val in enumerate(pose):
            leg, j = self.servo_index[i]
            v = clamp(val)
            self.angles[leg][j] = v
            if self.bm is not None:
                self.sliders[i].set_val(v)
        self._suppress = False
        self.update_pose()

    def _on_walk_tick(self):
        self.phase = (self.phase + 0.02) % 1.0
        self._walk_set(gait_pose(self.phase))


def main():
    sim = RobotDogSim()
    if "--test" in sys.argv:
        # Headless validation: exercise poses + the "typed angle" path.
        sim.set_pose(POSE_STAND)
        sim.set_pose(gait_pose(0.25))
        sim._on_text(0, "120")       # simulate typing 120 for FL Hip
        sim._on_slider(4, 140)       # simulate dragging FR Thigh
        sim.set_pose(POSE_FLAT)
        sim.fig.savefig("sim_test.png", dpi=80)
        print("OK: built UI, applied poses, typed + dragged, saved sim_test.png")
        return
    plt.show()


if __name__ == "__main__":
    main()
