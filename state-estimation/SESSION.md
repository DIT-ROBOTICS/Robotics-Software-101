# Session plan: Course 04, State Estimation ("Where Am I, Probably?")

For the presenter. Members never see this file: the worksheet shows no times. (The repo is public,
so anyone can still read it on GitHub. Keep it to timing and teaching notes.)

The session is about 4 hours. The core below is about 3 h 20 min, which leaves room for breaks
and questions. Everything runs in the `dit-course` image; no robot is needed.

| Part | Time | What happens |
|---|---|---|
| 1 · Back where it started. Or is it? | 20 min | Start with pose and odometry: the eyes-closed walk to the door, then x, y, θ, then `python3 sim.py --side` live (1 m straight, odometry right to a centimetre). Many members have never heard "pose" or "odometry"; go slowly. Then the puzzle figure: four laps of a 1 m square, odometry ends 43 cm and 29° off. Run `python3 sim.py` live. Everyone writes down a guess for the cause. Don't explain anything yet. |
| 2 · Frames | 25 min | "The door is on your left" vs "in the north wall". Frame and pose with the figure, then moving a point from one frame to another (do the arithmetic on the board once). TF tree, then the three `ros2 run tf2_ros` commands live. Quaternions: only "z = sin(θ/2), w = cos(θ/2)" and how to read one. |
| 3 · Odometry | 30 min | Two wheels, two numbers: work the 90° turn on the board. Then `sim.py --kinds`: track width alone (35 cm) vs random slip alone (7.5 cm). Ask the room which one calibration can fix before showing the answer. Gyro. |
| Try it 1 | 10 min | Calibrate: fix `TRACK_ODOM` and watch the systematic part disappear. |
| 4 · Noise and uncertainty | 30 min | Bathroom scale, then the 2000 readings figure (68% / 96%). Darts, then the 300-run cloud: say "this is what σ looks like in 2D". The tunnel and the phone's blue circle, then predict and update with the loop figure. Quiz cards. |
| 5 · The Kalman filter | 40 min | The desk: tape measure vs eye; ask the room what they would answer before showing 120.1. Step 1 by hand with the bells figure, then the 1D table, then **walkthrough 1** (about 12 min): stop at step 5 and ask the room what they would add. Then the EKF in words (no Jacobians), wheels + gyro, and the `robot_localization` config: read `odom0_config` together. |
| Try it 2 | 10 min | Tune the trust: change `R` in `kf1d.py`, predict the gain first. |
| 6 · Absolute fixes, and the answer | 30 min | Trilateration figure, GPS box (two minutes). Pinhole: a friend walking away, one formula, `camera.py` live, the 1 px and 5% focal-length lines. Then `sim.py --filter --push` and the error figure (ask what each column will do before showing it). `map → odom → base_link`: the tracing paper first, then the figure. On a robot box. Go back to the guesses from Part 1. |
| Take home | 5 min | Members tick the list; ask two of them to explain one item each. |

Core total: about 3 h 20 min, not counting breaks and questions. Part 7 (Go deeper) is for later,
at home: mention that it exists and that it runs the real `robot_localization`.

## Presenting

Show the worksheet itself on the projector and scroll it; members follow on their own laptops.
K toggles a laser pointer, on the worksheet and in the walkthrough. The walkthrough is in both languages: press L to switch.

## Before the session

The simulator needs `numpy`, which the image gained with this course, so everyone must `git pull`
and run `docker build -t dit-course docker/` again. Check, from the top of the repo:

```bash
docker run -it --rm -v "$PWD/state-estimation/code":/code dit-course python3 sim.py
```

It should print four lap rows, the last one 42.8 cm off.

## Notes

- Every number on the page comes from a seeded run, so members get exactly the same output.
  If someone gets different numbers, they edited a constant (or an old image without numpy).
- `figures.py` writes `code/out/*.svg`. When run through Docker, `code/out/` belongs to root on
  Linux: harmless, but `sudo rm -r code/out` is how to clear it.
- To change a figure on the page: edit `code/figures.py`, run it, then `python3 put_figures.py`
  (copies the new figures into `index.html` by their `aria-label`).
- The `robot_localization` demo in Part 7 needs `apt-get install -y ros-humble-robot-localization` in a
  throwaway container; it is not in the image on purpose (Go deeper only).
- If time runs short: tell the quaternion subsection instead of working it, skip the GPS box and
  Try it 2, and only show (don't run) the `robot_localization` config. That saves about 20
  minutes. Keep the pose/odometry opener, the puzzle, the cloud figure, walkthrough 1 and the
  error figure in Part 6.
- `sim.py --side` (Part 1's opener) uses the same seed as `python3 sim.py`: its numbers are the
  start of Part 1's run.
