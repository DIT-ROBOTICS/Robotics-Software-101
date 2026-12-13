# Session plan: Course 04, State Estimation ("Where Am I, Probably?")

For the presenter. Members never see this file: the worksheet shows no times. (The repo is public,
so anyone can still read it on GitHub. Keep it to timing and teaching notes.)

The session is about 4 hours (core target ~3 h 30 min, leaving room for breaks and questions;
timings TBD once the reworked prose and figures are filled in). Eight Parts fit the core only if
Parts 1, 3 and 8 stay short; the budget goes to Parts 2, 4, 6 and 7. The page does not depend on
running Python scripts; optional scripts live in `code/` and run in `dit-course` (no robot needed).

**Before the session:** send a short five-question form to gauge the room (read the localization
code? know what a covariance is? can say what an EKF does? tuned a filter? use the pose covariance
in your own code?). Pitch the core at the median answer; Go deeper serves the rest.

**Opening puzzle:** the pose nav receives jumps 15 cm sideways in one message (bug, or the filter
doing its job?), and two pose messages give the same position with very different covariances
(should nav treat them the same?). Answered by Part 7.

| Part | Time | What happens |
|---|---|---|
| Opening puzzle | TBD | Pose jumps 15 cm sideways; two identical poses with different covariances. Hold the answers for Part 7. |
| 1 · Why no sensor is enough (short) | TBD | Dead reckoning drifts without bound (4 laps of a 1 m square end 28 cm and −24° off); systematic vs random error table; absolute fixes don't drift but are noisy, intermittent and sometimes wrong. |
| 2 · How wrong? Uncertainty as a shape | TBD | Noise and the Gaussian; covariance drawn as an ellipse; how uncertainty moves through motion (heading uncertainty stretches it sideways); the Bayes filter loop (predict grows, update shrinks). |
| 3 · What a sensor really measures (short) | TBD | Measurement model `z = h(x) + noise` on the LiDAR beacon (range and bearing); one-shot fixes (trilateration) vs feeding measurements directly to a filter. |
| 4 · Cameras: from pixels to a pose | TBD | Pinhole model and intrinsics; checkerboard calibration and bad-calibration effect; lens distortion in one picture; ArUco markers; homography vs `solvePnP`; camera noise shape (small lateral, large depth growing with distance); where learned detectors fit (→ course 06). |
| 5 · The Kalman filter in 1D | TBD | Two guesses weighed by variance; predict, gain, update in three equations; gain as model-vs-sensor trust trade-off; Walkthrough 1 (1D Kalman filter, step by step). |
| 6 · The Extended Kalman Filter | TBD | 2D state and covariance; curved models and tangent-line linearization; EKF matrix equations side by side with 1D + symbol table (x, P, F, Q, H, R, K); covariance ellipses figure; simulated 4-lap comparison (wheels only, wheels+gyro, global, with and without a 10 cm push) + assumptions table. |
| 7 · Using the confidence | TBD | Reading covariance in a pose message (entries, units, 2σ ellipse); outlier gating (Mahalanobis distance in words) and what happens without a gate; tuning Q and R (overconfident vs underconfident, checking logs); why `map → odom` jumps are the filter working; what nav and Main should do; back to the opening puzzle. |
| 8 · Why don't we use SLAM? (short, discussion) | TBD | What SLAM estimates (landmarks, loop closure); members argue the trade-off before the answer; why a competition robot on a known field doesn't need it; when SLAM is the right tool and the middle ground (AMCL on a prebuilt map). |
| 9 · Go deeper | (not in the session) | EKF Jacobians + worked step, Mahalanobis gating maths, full LiDAR beacon pipeline, homography/PnP & calibration equations, on a ROS robot (TF, quaternions, `map → odom → base_link`, `robot_localization`, common failures), Joseph form/UKF, particle filter (AMCL), NEES, depth cameras & scan matching (X1/X2), tracking another robot (IMM), sensor timing, SLAM in depth. |
| Take home | TBD | Members tick the list; ask two of them to explain one item each. |

Core total: TBD (aim for ~3 h 30 min, not counting breaks and questions).

## Presenting

Show the worksheet itself on the projector and scroll it; members follow on their own laptops.
K toggles a laser pointer, on the worksheet and in the walkthrough. The walkthrough is in both languages: press L to switch.

## Before the session

The Go deeper TF commands and optional Python scripts run in `dit-course` (which includes `numpy`).
Check the container before class if you plan to run the optional `tf2_echo` check:

```bash
docker run -it --rm dit-course ros2 run tf2_ros static_transform_publisher --x 0.1 --frame-id base_link --child-frame-id camera_link
```

## Notes

- The page does not depend on running the Python scripts in `code/` (`beacon_assoc.py`, `trilat.py`, `cam_pose.py`, `kf1d.py`). They are kept seeded in `code/` for curious members who want to experiment after class (note `dit-course` has numpy without OpenCV, so `cam_pose.py` implements DLT homography and Gauss-Newton PnP in numpy).
- The simulated robot's numbers and plots are fixed on the page. They come from `state-estimation/figs/gen_figs.py` (kept out of `code/` so members read the results and assumptions instead of running a simulator). Re-run it in `dit-course` if any assumption changes.
- If time runs short: TBD once timings are set (keep Parts 1, 3, and 8 short; protect Parts 2, 4, 6, and 7).
