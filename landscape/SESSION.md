# Session plan: Course 07, Robot Software Landscape ("A View from Above the Stack")

For the presenter. Members never see this file: the worksheet shows no times. (The repo is public,
so anyone can still read it on GitHub. Keep it to timing and teaching notes.)

DRAFT: written one Part at a time. Times are filled in as each Part is written.

The session is about 4 hours. The core below aims at about 3 h 30, which leaves a little room for
breaks and questions. This course has no puzzle (see PLAN.md): it opens directly on the anatomy of
a robot stack.

| Part | Time | What happens |
|---|---|---|
| 1 · The map, in one picture | 20 min | The map figure first, then the box table: one sentence per box, naming the course; don't re-teach any of them. Stress the loop sentence. Under and beside in one minute each. "Not every robot fills the boxes the same way" sets up Parts 5–6. On-a-robot box: each group points at its box. Three think-first cards. |
| 2 · Between the layers: timing | 35 min | Stamps and age (the three highlighted lines). Everyone writes down the two numbers in the "Before you read on" box. Run `pipeline.launch.py` live, then `hz` and `delay` side by side: stress "rate and age are two different measurements". Explain the 370 ms with the line of 10 pictures. Run `depth:=1`. The comparison table, then "does a new message replace the old one, or add to it?". Speed × age table in one minute; the `lookup_transform` line. Latency-budget table: point at the queue row. Clocks box: tell it. Cards, then Try it (10 min). |
| 3 · The firmware boundary, and stopping safely | 30 min | Point at the Control → Actuators arrow on Part 1's map. Linux vs MCU table (hard vs soft real-time, bare-metal vs RTOS: recap, don't re-teach OS-2). Serial bridge vs micro-ROS over UART/CAN, then walk through the boundary SVG. "Before you read on" card before running `fake_mcu.py off` + `driver.py` and `kill -9`. Show the 8 watchdog lines, then run `fake_mcu.py` live and restart `driver.py`. Hardware e-stop, normally-closed wiring, fail-safe defaults, and the 3-layer safety table. On-a-robot box ("ROS topic is not an e-stop"), cards, Try it (8 min). |
| 4 · Simulation | 15 min | Point back to the tools beside the stack noted in Part 1. Walk through the swapped-ends SVG (same ROS 2 stack above, real robot vs Gazebo / Isaac Sim below). Sim-to-real table and domain randomization in two minutes. Mention in one sentence that a recorded `ros2 bag` lets you replay a bug (members already know rosbag), then use "Data as the bottleneck" to bridge into Part 5. Three think-first cards. |
| 5 · Industry now | 40 min | Walk through the two-robot SVG (factory arm vs self-driving car on Part 1's map), then the four domains and summary table (as of 2026: factory arms, warehouse AMRs, self-driving cars, humanoids). Tell the Waymo vs Tesla box. Walk through the modular vs hybrid learned stack SVG, stressing what stays underneath (Control, timing, watchdogs, e-stop), plus teleop vs sim-to-real RL. Job-roles table and student skills. Run the group exercise (12 min, pairs or tables, share two examples), then three think-first cards. |
| 6 · The research frontier | ~35 min (rough draft) | VLAs (π0, Gemini Robotics, GR00T), world models and WAMs (pixel vs latent JEPA, SVG), continual learning and catastrophic forgetting, and the 4 ways to adapt a big pretrained model (prompting, freeze backbone, LoRA, full fine-tuning) with the comparison table and rule of thumb. Check every name against the latest papers before the session. |
| Take home | 5 min | Members tick the list; ask two of them to explain one item each. |

Core total: Parts 1–6 ≈ 2 h 55 (+ 5 min Take home ≈ 3 h 00, rough draft for Part 6), leaving room for breaks, questions and discussion.

## Presenting

Show the worksheet itself on the projector and scroll it; members follow on their own laptops.
K toggles a laser pointer.

## Before the session

Nothing new in the image. Check, from the top of the repo:

```bash
docker run -it --rm --name robot -v "$PWD/landscape/code":/code dit-course bash
# Part 2:
ros2 launch pipeline.launch.py            # after 2 s: about 20 detections/s, age about 370 ms
ros2 launch pipeline.launch.py depth:=1   # about 20 detections/s, age 50-85 ms
# Part 3 (two terminals; docker exec -it robot bash):
python3 fake_mcu.py off                   # kill driver.py -> wheels stay at 0.50 m/s
python3 fake_mcu.py                       # kill driver.py -> WATCHDOG stops in 0.20 s
python3 driver.py
```

## Notes

- Part 2, Try it answers (measured 2026-12-12): `WORK = 0.020` with depth 10 gives 30 detections/s,
  21 ms old (it keeps up, no queue). `WORK = 0.040` gives 25/s, and the age climbs for about 2 s
  and settles at about 360 ms: the ceiling is set by depth × 33 ms (the line of 10 pictures),
  not by the work. That is the point to make if a member is surprised.
- The `[ERROR] ... process has died ... exit code -2` lines after Ctrl+C come from launch and are
  harmless; the page cuts them.
- Part 3, Try it notes (verified 2026-12-12): killing `driver.py` with Ctrl+C or `kill -9` leaves
  `fake_mcu.py off` printing `wheels: 0.50 m/s` indefinitely; with watchdog on it logs
  `WATCHDOG: no cmd_vel for 0.20 s, wheels stopped` and publishes the same string on `/mcu/status`,
  then logs `cmd_vel back: driving again` when `driver.py` restarts.
- Part 4 dropped rosbag (members already know `ros2 bag`); keep the bag mention to one sentence and
  move quickly into the data-bottleneck bridge to Part 5.
- Part 5 facts are a 2026 snapshot (IFR 2026, Amazon Proteus / 1M robots, Waymo / Tesla / Wayve,
  Boston Dynamics electric Atlas, Agility Digit, Figure Helix). Refresh company examples and
  deployment status each year before teaching.
- Part 1 uses the shared series-wide architecture diagram (`assets/archmap.js`, `data-map="series"`), and Parts 3–6 match its box names.
- Part 6 facts are a 2026 snapshot (π₀, Gemini Robotics, GR00T, V-JEPA, LoRA); refresh before teaching.
