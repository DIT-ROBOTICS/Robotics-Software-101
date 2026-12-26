# Session plan: Course 05, Decision-Making, Planning and Control ("From Goal to Motion")

For the presenter. Members never see this file: the worksheet shows no times. (The repo is public,
so anyone can still read it on GitHub. Keep it to timing and teaching notes.)

DRAFT: written one Part at a time. Times are filled in as each Part is written.

The session is about 4 hours. The core aims at about 3 h 30 min, which leaves a little room for
breaks and questions. This course has no puzzle (see PLAN.md): it opens briefly on the four
questions and the generic decision-layer shape (stated as known), then introduces the toy match.

| Part | Time | What happens |
|---|---|---|
| 1 · Opening: four questions, one toy match | – | Short opening: the four questions, the generic shape diagram (receivers → blackboard → tree → actions, stated as known, not taught), and the toy match (field, stand-ins table, one live run with `--speed 3`). Straight on to Part 2. |
| 2 · Threads and the blackboard | – | The threads figure. Run `receiver_demo frozen` then `thread` live; data-age chart and queue figure for `spin_some`; trade-off table. OS‑2 recap in two minutes. Level 1 in words; Level 2 (`getset`, trace, `locked`); Level 3 (`order` vs `rule`). Think-first cards and four-question checklist. |
| 3 · From a state machine to a behavior tree | – | Startup FSM vs tangled strategy FSM; building blocks figure; read the toy match tree alongside `match.xml` / `tasks.xml` (`--status 0 7`); Think box ("what is missing?"); `match_clock.xml` (`--status 89.9 94`), live `ReactiveFallback` → `Fallback` break; On-a-robot box (match timer); Think-first cards. |
| 4 · Asking another node, and knowing it worked | – | Kept short (one concept, one bug, one fix): why a topic is not enough (one paragraph) + ROS 2 action exchange figure (no action-node code in core); the bug (`toy_match` 95 vs 85 score, "a check that ends on a timer is not a check"); the fix in the tree (`match_checked.xml` figure + short XML change); Think-first cards. (`RosActionNode`, cooperative cancel, and mock testing moved to Go deeper.) |
| 5 · Choosing where to go | – | Scoring every target (four multiplicative factors, why multiply not add); greedy vs fixed sequence vs look-ahead + clock; beyond our robot (two robots, warehouse fleets); how nav gets there (A* and inflated costmaps in one picture). |
| 6 · Following the path: control | – | Recap wheel PI loop (I, windup clamp, no D); pure pursuit (look-ahead trade-off, Nav2 controller profiles); late/jittery control loop shakes; beyond our robot (cascaded loops, MPC, arm IK). |
| 7 · Go deeper: actions, planning and control for later | – | Point to the Go deeper boxes (`RosActionNode`, cooperative cancel, mock testing) and list items for after the session. |
| Take home | – | Members tick the list; ask two of them to explain one item each. |

## Before the session

- Pre-session 5-question form (see PLAN.md) to gauge the room (mutex, BT XML, BT node, A*, PID) and pitch the core at the median answer.
- Members rebuild the image if they haven't since Course 04 (`docker build -t dit-course docker/`:
  it gained BehaviorTree.CPP), then in the container `cd /code && colcon build` once (a few
  seconds).

## Notes

- The toy match is deterministic: everyone gets the same log.
- Part 1 shows the run without its last two lines (the robot's count, 95, and the crates really
  in the zone, 85). Members who run it will see them; the Try it says Part 4 explains them. Don't
  turn it into a puzzle: say "yes, Part 4" and move on.
- Part 2, Try it step 3 (only the tree uses `mark_locked`): marks are lost from sides 2 and 3,
  the tree's, not the firmware's. In our runs, 3365 to 5651 lost. The locked writer is the
  victim: the unlocked writer's stale `set()` overwrites its work. Good to ask before revealing.
- Part 2's `spin_some` (queue depth 10) gives data about 0.5 s old: `spin_some()` takes one
  message per subscription per call, the rival publishes twice per tick, the queue stays full.
  This was found while writing the demo.
- Wording on the page is general ("the decision layer" / 「決策層」), not tied to how the club's own Main is built.
- `--speed 3` plays the match at 3x real time (about 33 s), good on the projector. Without
  `--speed` it runs instantly. `--no-rival` keeps the rival at home.
- The tree XML is read from `code/src/match_demo/trees/` on each run, so edits need no rebuild.
- Part 3, Try it step 3 (changing `ReactiveFallback` to `Fallback` in `match_clock.xml`): `KeepRunningUntilFailure` stays `RUNNING` for the whole match, so plain `Fallback` never re-checks `match_time >= 90`; the robot chases crate H until 100 s just like `match.xml`.
- Part 3, Try it step 4 (changing `90` to `85`): at 85.0 s the robot is already carrying crate G home. `Put` is halted, `GoHome` takes over, delivers crate G into our zone (85 real points), and stops without calling `AddScore` (so the robot's own score stays 80). Also a good reminder of why `GoTo::onHalted()` cancels only its own `goal_id_`: `GoHome` starts its new goal before `Put`'s `GoTo` is halted.
- Part 4, Try it step 2 (`toy_match match_checked.xml --no-rival`): crate B is still on the field, so `TakeChecked` succeeds on attempt 1 (`12.3 s`), delivers A–G (`84.7 s`), cancels H at `90.0 s`, parks at `95.8 s`, and ends with 95 counted and 95 real.
- Part 4, Try it step 3 (removing `<Fallback>` and `<Gripper cmd="open"/>` in `match_checked.xml`): `TakeChecked` returns `FAILURE` on crate B at `14.3 s`, which propagates to `KeepRunningUntilFailure` and ends the mission loop immediately with only crate A (10 points).
- Part 4, Try it step 4 (changing `num_attempts="2"` to `1` in `TakeChecked`): saves 1.5 s on crate B, so the robot grabs crate H at `89.0 s`. At `90.0 s`, `GoHome` halts `Put` and drives crate H into our zone (`98.0 s`, 105 real points) while skipping `AddScore` (robot counts 85). Connects back to Part 3's Try it step 4 and shows the retry-vs-time trade-off.
