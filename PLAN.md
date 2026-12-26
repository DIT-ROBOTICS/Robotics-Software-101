# DIT software courses (plan)

Seven courses of at most 4 hours each, plus extended pages for self-study. All introductory: the
goal is a mental map of the whole robot software stack, not mastery of any one part.

Every course has two sides. It starts from what our robots really do, so members see why it
matters, and then goes beyond our robots to the broad robotics knowledge behind it, so it still
makes sense on any robot or in industry. Examples are small programs of our own, run in the
club's Humble container; "On a robot" boxes describe common situations (SSH into the robot,
containers, devices with custom names, an MCU agent) without tying the course to one group's
code. The robot repos are private and this site is public, so worksheets never quote them.

| Course | On our robot | Beyond our robot |
|---|---|---|
| OS‑1 | how every group starts, stops and debugs its software | any Linux system: servers, phones, cars |
| OS‑2 | executors, threads, firmware: why a callback is late or a count is wrong | how any computer works, from an MCU to a data centre |
| Networking & Virtualization | robots, laptops and containers talking over Wi‑Fi | the internet's layers; containers and VMs in industry |
| State Estimation | localization (beacons, odometry, IMU, cameras); vision's poses | GPS, SLAM, self-driving perception |
| Decision-Making, Planning and Control | main's strategy, nav's planner and controller, the firmware's wheel loop | task allocation in warehouses; planning in games and logistics; feedback in cars and drones |
| ML with Robotics | not tied to club work (detectors on the robot: extended page X3) | deep learning from the ground up: classic ML, probability, networks, generative models, RL |
| Robot Software Landscape | how our groups fit together | how industry's robots are built |

Suggested order: OS‑1 → OS‑2 → Networking & Virtualization → State Estimation → Decision-Making,
Planning and Control → ML → Landscape. Dates are on the site's schedule page (`schedule.html`).

There is no separate control course (decided 2026-12-08). Members already learn PID, encoders and
mecanum kinematics in the club's STM32 tutorial, so the rest of control (following a path, why a
late loop shakes, what lies beyond PI) is one Part at the end of Decision-Making, Planning and
Control. Odometry as forward kinematics is a paragraph in State Estimation.

## How each course is planned

Every course below has the same five pieces:

- **Through-line:** one question the whole session answers. Every Part moves it forward; if a
  Part doesn't, it belongs in Go deeper.
- **Running example:** one small program or setup of our own that every Part comes back to.
- **Core:** six Parts, about 3.5 hours (OS‑1 has seven: it opens with a short computer-architecture
  intro that every later course relies on). Part 1 is always a puzzle: something goes wrong in the
  running example, members guess why, and the rest of the session explains it. Puzzles stay
  candidates until they are reproduced in the container.
- **Go deeper:** ideas that take longer to sink in, for after the session.
- **Why it matters:** why a member should spend 4 hours on it.

And every course keeps the balance above: at least one Part or box that goes beyond our robots.

**Exception: course 06 (ML).** It teaches deep learning itself, which the club's current work
doesn't use much, so it has no through-line, no running example and no puzzle. Its Parts follow
the subject in order, each building on the one before.

**Exception: course 05 (Decision-Making).** No puzzle (decided 2026-12-12): the toy match
needed too much context before the problem made sense. The toy match stays as a plain example
that the Parts use, and the core opens on what Main is for.

**Exception: course 04 (State Estimation).** No puzzle (decided 2026-12-12): the 4-lap drift is
shown in Part 1 as motivation, not a mystery, and Part 1 draws the whole localization system once
before the other Parts fill in its boxes.

**Exception: course 07 (Landscape).** No puzzle and no running example (decided 2026-12-12). It
is about the robot as one system and robotics as a field, not about one program, so a mystery or a
toy robot would only add context to learn first. Every Part comes back to one picture instead: the
stack map of Part 1. The examples are three small standalone demos (message age, a watchdog,
rosbag), each understandable on its own. It assumes the other courses: it never re-teaches a layer,
and it doesn't teach sensor or actuator basics (members already know them).

---

## 1. OS‑1: Files and Processes

**Title:** Ctrl+C Is Not Enough: the Life and Death of a Process (Ctrl+C 不夠用：process 的生與死)

**Through-line:** how robot software actually runs on a Linux computer, from `ros2 launch` to the
moment you try to stop it.

**Running example:** a small stack of our own (a launch file, two nodes, a fake serial device),
run in the Humble container.

**Core:**
1. **Puzzle:** Ctrl+C is the normal way to stop a launch, but one day its terminal is out of
   reach (a start-up script, a teammate's tmux, a dropped SSH session), so you `kill` it from
   another terminal. The launch is gone, but its nodes are still in `ros2 node list`.
2. **Inside the computer** (intro level): CPU, cores and registers; cache, RAM and SSD as one
   hierarchy, with latencies measured on a real laptop (1.7 ns L1 to 65 µs SSD); the kernel as
   the program that shares cores, RAM and devices.
3. **A node is a process:** a program is a file on the SSD; running it makes a process in RAM.
   PID, parent, the process tree; fork + exec; `ps --forest`, `/proc`. A container's processes
   are ordinary processes with their own view: they show up in `ps` on the host.
4. **Stopping a process:** signals. Ctrl+C = SIGINT, `docker stop` = SIGTERM then SIGKILL after
   the grace period, a closed SSH session = SIGHUP, SIGKILL can't be caught. Why a launcher must
   pass signals on to its children, and what is left behind when it can't (orphans).
5. **Daemons:** a process with no terminal that keeps running in the background. Keeping work
   alive after SSH drops (tmux, `nohup`); daemons members meet: the Docker daemon, `ros2 daemon`
   (stale node lists), an agent that owns a device (`micro_ros_agent`). How to find, inspect and
   stop one.
6. **Who may touch this file** (kept simple): every file has an owner and a group; your process
   runs as a user (`id`); read r and w in `ls -l`. Examples: a `build/` folder owned by root
   after building as root in a container (why compose files pass the user ID); `/dev/...` is a
   file, often a symlink with a friendly name; what a privileged container skips.
7. **Code you didn't compile:** executable vs shared library, plugins loaded at runtime, `ldd`,
   "undefined symbol" / "plugin failed to load"; sourcing an overlay on top of an underlay, and
   why the wrong `setup.bash` loads the wrong version of a package.

**Go deeper:** udev rules (how a device gets a stable name), the full permission bits, the
`dialout` group; systemd services (starting software at boot); `strace`, `top`, more of
`/proc`.

**Why it matters:** every node is a Linux process. Nodes that won't stop, things that die when
SSH drops, permission errors and "works on my machine" library problems are what block members
most, and all of them are OS problems, not ROS problems.

## 2. OS‑2: Memory, Concurrency and Devices

**Title:** Below the Node: a Deep Dive into Memory, Threads and Devices (node 之下：深入記憶體、執行緒與裝置)

**Through-line:** what the computer is really doing while your node runs: where its data lives,
who gets the CPU when, and how bytes arrive from a device.

**Running example:** one C++ node with two callbacks that share a counter (and, in Part 6, a
serial reader), run first as written and then "made faster" with a multi-threaded executor.

**Recaps:** a short "Recap" section (unnumbered, skippable) sits just before the Part that needs
it: ROS 2 C++ basics plus executors and callback groups before Part 1; services and clients before
Part 5's deadlock. Each has a full, commented reference program in `src/os2_demo/src/ref/`. The
presenter decides per room whether to teach a recap or pass over it quickly.

**Core:** six Parts. No computer-architecture Part: OS‑1 Part 2 already gives the picture
(instructions, registers, the four memory levels), and the time goes to scheduling instead.
1. **Puzzle:** a slow callback keeps a fast one waiting, so a teammate puts each callback in its
   own callback group and switches to a multi-threaded executor. Now the counter they share comes
   out wrong: "expected 200000, got 121097", a different number every run. (Reproduced
   2026-12-10: the executor swap alone is safe, 5 of 5 runs gave 200000, because callbacks with no
   group share the node's default mutually exclusive group; with one group each, 6 of 6 runs lost
   updates, 121k–171k.)
2. **Virtual memory (short; cut 2026-12-15 to make room for Part 5's lock implementation):**
   every process gets its own address space, so a bad pointer is a segfault in your process and
   not a corrupted neighbour. One sentence on shared memory (how DDS can pass large messages
   without copying, and why containers set `ipc: host`). Pages and page tables move to Go deeper;
   Part 6's box makes the MCU contrast (one address space, no protection).
3. **Threads and the OS scheduler:** process vs thread (threads share one address space, which is
   what makes the puzzle possible). More threads than cores, so the kernel takes turns:
   scheduling schemes from the familiar to Linux's: first come first served, round robin with a
   time slice, priorities (and starvation), Linux's fair scheduler (each thread gets its share;
   `nice`), and real-time priorities (`SCHED_FIFO`, `chrt`) that always win. Demo: a 1 ms sleep
   loop on one core, idle, then sharing the core with 3 busy loops, then with `chrt -f 50`
   (measured 2026-12-10: worst lateness 3.4 ms idle, 8.8 ms loaded, 0.036 ms real-time; `chrt`
   needs `docker run --cap-add SYS_NICE`). Why a busy CPU makes a timer late, and why hard
   real-time loops still go on the MCU.
4. **Executors and callback groups:** the executor is a second scheduler, inside one process: it
   picks which ready callback runs next. Single- vs multi-threaded executors; callback groups
   (mutually exclusive vs reentrant) decide what may run at the same time, not the executor.
   Then "Who turns the loop" (added 2026-12-24, `own_loop.cpp`): `spin`, `spin_some`, `spin_all`,
   `spin_until_future_complete`; a node with its own loop sees no messages until it spins
   (`none` vs `some`), and with a queue of 10 `spin_some` reads data a full round old (`deep`,
   ~200 ms) unless the queue is 1 or it uses `spin_all` (`all`). 05 Part 2 builds on this.
   Explains the puzzle. Pitfall: the node keeps only a weak reference to its groups, so a group
   held in a local variable is deleted when the constructor returns and its callbacks never run,
   with no error (hit while reproducing the puzzle).
5. **Synchronization:** on the puzzle's counter, inside one node. **Data race** (two threads touch
   the same memory at once, one writing: undefined behaviour) vs **race condition** (the result
   depends on who runs first). `counter++` is read, add, write: why two threads lose updates.
   A mutex and `std::lock_guard<std::mutex>` (lock on construction, unlock at end of scope, RAII);
   the rule: the lock must cover the whole read-modify-write, and every thread must take the
   same mutex. Deadlock: a callback that calls a service and waits for the reply, on a
   single-threaded executor: the reply can only be handled by the thread that is waiting. Our
   own small C++ example, taught here in full. (Course 05 takes the same rule up to the
   blackboard, where the lock lives in a library and order becomes a game-logic question; don't
   teach those here.)
   **How a lock is built** (added 2026-12-15, the part that carries over to firmware): a lock
   needs one step no other core can split, and only the hardware can give it: an atomic
   test-and-set or compare-and-swap (on x86 a `lock`-prefixed instruction; on Cortex-M3 and up,
   `LDREX`/`STREX`; Cortex-M0 has neither). A spinlock built from `std::atomic_flag` (about 6
   lines, worth showing). Why spinning wastes a core, so a Linux mutex sleeps instead: the fast
   path stays in user space, and only a contended lock asks the kernel to put the thread to sleep
   (futex). On a single-core MCU there is no other core, so the critical section is "turn off
   interrupts" (FreeRTOS `taskENTER_CRITICAL`), which must stay a few lines long. FreeRTOS mutex
   vs binary semaphore: the mutex has priority inheritance, linked back to Part 3's priorities
   (priority inversion itself stays in Go deeper). The Go deeper box on `std::atomic` folds into
   this.
6. **Interrupts and devices:** one idea: how a byte gets from the UART to your node. Polling vs
   interrupts vs DMA; the interrupt on the MCU side, the driver and `read()` on the Linux side
   (`/proc/interrupts`). Exceptions in one paragraph, linked back to Part 2's segfault. A short
   box: the same ideas on an MCU. What an embedded system is (one program, one address space, no
   virtual memory: linked back to Part 2), the super loop, then an RTOS (tasks, priorities, timer
   interrupts; FreeRTOS, linked back to Part 3's priorities), and micro-ROS vs a serial bridge
   (rclc on the MCU, the agent on the computer; course 07 Part 3 goes further). Added 2026-12-15
   so the series also speaks to firmware members.

**Code shown (OS‑2 Parts 1, 3, 4, 5; about 50 lines on the page in all):** Part 1: the two
callbacks' body (`count_++`, 3 lines), the two group lines and the one-line executor swap; output
"expected 200000, got 12xxxx". Part 3: the sleep-loop program (~10 lines of C). Part 4: the 2
lines that put both callbacks in one mutually exclusive callback group (fixed without a mutex).
Part 5: plain C++, no ROS (~12 lines: two `std::thread`s, `counter++` a million times each), then
a highlighted 2-line change (`std::mutex m;`, `std::lock_guard`); a walkthrough of `counter++` as
load, add, store with the two threads side by side (bug → fix). The deadlock example (~15 lines).

**Go deeper:** PREEMPT_RT and the rest of real-time Linux; cache lines and why data layout
matters (a pointer-chasing measurement; `os-1/code/memory_latency.cpp` could be reused); page
faults and the out-of-memory killer; priority inversion; seeing where a hung program is stuck
(`py-spy dump`, gdb `thread apply all bt`).

**Why it matters:** concurrency bugs in ROS (deadlocked executors, callbacks that never run, data
races between timers and subscriptions) are hard to reason about without this model, and the
same locks, built from the same atomic instructions, protect data shared between a task and an
interrupt handler in firmware; and "why is my loop late on the robot?" starts from the
scheduler. It is also the bridge to firmware:
interrupts and device I/O are where Linux meets the MCU.

**Built (2026-12-10, `os-2/`):** two recaps (ROS 2 C++ + executors and callback groups before
Part 1; services and clients before Part 5), Parts 1–6, Go deeper (gdb, `std::atomic`, lock order
and priority inversion, PREEMPT_RT, cache lines, OOM), Walkthrough 1 (`walk/counter-race.html`:
`counter++` as load/add/store on two cores, then the mutex). Code: `os2_demo` (ROS) and `c/`
(plain C/C++, `make`). Deadlock example is `ask_blocking` (C++), fixed by the recap's `add_client`.
Polling vs blocking is measured with `reader.c` on a named pipe; `/proc/interrupts` is read on the
host (Docker hides it). The image gained `gdb`. Core with quick recaps: about 3 h 25 min.

**Rework built (2026-12-23):** Part 2 is the two demos (`addr`, `crash`) plus one paragraph each on
the per-process table and shared memory; pages, the figure and `/dev/shm` moved to a Go deeper box.
Part 5 ends with "How a lock is built" (`race_spin.cpp`: a 2-line `std::atomic_flag` spinlock) and
"Spinning or sleeping" (`hold.cpp`: same 0.43 s on the clock, 0.36 s CPU spinning vs ~0.01 s with
`std::mutex`; futex in words). The MCU locks (interrupts-off critical section, FreeRTOS mutex vs
binary semaphore, priority inheritance) sit in Part 6's Beyond Linux box, after FreeRTOS is
introduced. Go deeper cut: gdb, PREEMPT_RT, `std::atomic` (folded into Part 5). SESSION.md: Part 2
15 min, Part 5 55 min; core still 3 h 25.

## 3. Networking & Virtualization

**Title:** Where Did My Message Go? Networks, DDS and Containers (我的 message 去哪了？網路、DDS 與容器)

**Through-line:** the trip a message takes from one node to another (same machine, another
container, another computer over Wi‑Fi), and what can stop it at each step.

**Running example:** a talker and a listener of our own, in two containers on one laptop that
play "the robot" and "the laptop": first with `--net host`, then on Docker's bridge network (where
they behave like two computers on one Wi‑Fi), then with `--net host --ipc host`.

**Core:**
1. **Puzzle** (reproduced): both containers started with `--net host`, as robot containers are.
   `ros2 topic list` shows `/chatter` and `topic info` counts one publisher and one subscriber, but
   no message arrives (and `ros2 node list` misses the talker). Without `--net host` it works.
   Answer in Part 5: same addresses → same participant ID prefix → Fast DDS uses shared memory, but
   each container has its own `/dev/shm`; `--ipc host` fixes it.
2. **Four layers, bottom up, one section each:** link (next box, MAC address, MTU; `ip addr`),
   network (IP address, `/16`, routers and the default gateway; `ip route`, `ping`, and `ip neigh`
   where IP meets the link), transport (ports, `ss`; TCP vs UDP), application (the language two
   programs agree on: HTTP, SSH, DDS's RTPS). The application section is DDS discovery: unicast,
   broadcast, multicast; the two steps (multicast "I'm here" on 7400, unicast "here's what I
   have" on 7410, data on 7411) read off `tcpdump`; seeing a topic proves only discovery. Ends on
   one real packet with all four layers and a tool per layer. `ROS_DOMAIN_ID` and Wi‑Fi that
   drops multicast are one "On a robot" box (competition day).
3. **QoS:** DDS's own promises on top of UDP: reliable vs best effort, durability (why a node that
   starts late never gets the map), and what happens when two sides disagree.
4. **VM vs container:** what each isolates; a container is processes with their own view
   (namespaces, back to OS‑1); images and layers.
5. **Docker networks:** bridge vs `network_mode: host`, NAT and port mapping; why ROS containers
   usually run on the host network; bridging DDS across networks that don't carry multicast
   (e.g. Zenoh).

**Go deeper:** watching DDS traffic in Wireshark; clocks on two computers (NTP / chrony) and the TF
errors a clock offset causes; large messages over Wi‑Fi; Cyclone DDS peers and `rmw_zenoh` for
networks without multicast; DNS and mDNS; ROS 2 security (SROS2).

**Built:** `networking/` (2026-12-05), core about 2 h 45. Part 1 defines a container before the
puzzle. Revised 2026-12-10: the old Parts 2–4 (addresses/packet, UDP+QoS, discovery) became Part 2
(the four layers, discovery as the application layer) and Part 3 (QoS only); the `iptables`
multicast-drop demo moved to Go deeper with the discovery server, Cyclone peers, Zenoh, image
layers and publishing a port.

**Why it matters:** robots talk to laptops over Wi‑Fi, and our whole dev setup runs in Docker.
"I can't see the topic" is the networking problem members will actually debug, and it can't be
solved by guessing.

## 4. State Estimation

**Title:** Stochastic Self‑Localization: Where Am I, Probably? (隨機的自我定位：我「大概」在哪？)

**Restructured 2026-12-13:** the club already knows the breadth (what localization is for, which
sensors we use, how the pipeline is wired, TF). What members of other groups lack is the theory
underneath: what "how sure" means, what an EKF does, and what to do with the confidence it
publishes. So this course is about **uncertainty and estimation**, and our robot is only the
running example. The step-by-step tour of our pipeline, the beacon pipeline and the ROS/TF
mechanics leave the core; the deep material goes to Go deeper. The drafted page
(`state-estimation/`) predates this and must be reworked to match. Cameras keep a full core
Part, and a short closing Part asks why we don't use SLAM.

**Through-line:** every pose the robot publishes is a guess with an error bar. Where does the
error come from, how does a filter shrink it, and what should the rest of the robot do with it?

**Before the session:** a five-question form to gauge the room (read the localization code? know
what a covariance is? can say what an EKF does? tuned a filter? use the pose covariance in your own
code?). Pitch the core at the median answer; Go deeper serves the rest.

**Running example:** a 2D robot simulated by us (`state-estimation/figs/gen_figs.py`) on the
3 × 2 m field: wheel odometry, a MEMS gyro, a 2D LiDAR seeing beacons, a camera seeing a marker,
against the true path. Members read its results and stated assumptions; they don't run it.

**Opening puzzle:** the pose nav receives jumps 15 cm sideways in one message. Bug, or the filter
doing its job? And two pose messages give the same position with very different covariances:
should nav treat them the same? Answered by the end.

**Core:**
1. **Why no sensor is enough** (short): dead reckoning drifts without bound (four laps of a 1 m
   square end 28 cm and −24° off, one figure); systematic vs random error in one table; absolute
   fixes don't drift but are noisy, intermittent and sometimes wrong. So we need to combine them,
   and to combine them we need to know how wrong each one is.
2. **How wrong? Uncertainty as a shape:** noise and the Gaussian; covariance drawn as an ellipse;
   how uncertainty moves through motion (the ellipse grows, and heading uncertainty stretches it
   sideways as the robot drives); the Bayes filter loop: predict (grows), update (shrinks).
3. **What a sensor really measures:** the measurement model, z = h(x) + noise, on the LiDAR
   beacon (range and bearing to a known post). One-shot fixes (trilateration) vs feeding
   measurements to a filter. Short: it sets up the camera Part and the filter.
4. **Cameras: from pixels to a pose:** the pinhole model and the intrinsics; calibration (what
   the checkerboard is for, what a bad calibration does); lens distortion in one picture; markers
   (ArUco) and why they are easy to find; **homography vs `solvePnP`** (a flat-floor shortcut vs a
   full 3D pose: what each needs, when each fails, the side-by-side figure); the camera's noise
   shape (sideways error small, depth error large and growing with distance), which is what the
   filter needs to know. Where learned detectors fit, pointing to course 06.
5. **The Kalman filter in 1D:** two guesses weighed by their variances; predict, gain, update in
   three equations; the gain as a trade-off between trusting the model and trusting the sensor;
   Walkthrough 1 (one 1D Kalman filter, step by step).
6. **The Extended Kalman Filter:** the 2D state and covariance; curved models and the tangent-line
   linearization; the EKF predict/update equations in matrix form, side by side with their 1D
   counterparts, and a table of what x, P, F, Q, H, R and K are for our robot; the covariance
   ellipses figure; the simulated 4-lap comparison (wheels only, wheels and gyro, global filter,
   with and without a 10 cm push) with a short assumptions table.
7. **Using the confidence:** the Part members of other groups need most.
   - Reading the covariance in a pose message: which entries matter, units, a 2σ ellipse.
   - Outliers: gating a measurement by how surprising it is given the current uncertainty
     (Mahalanobis distance in words); what happens without a gate.
   - Tuning Q and R: an overconfident filter (Q, R too small) ignores good fixes, then jumps; an
     underconfident one is noisy. How to tell from logs (are errors inside the ellipse about as
     often as they should be?).
   - Jumps: why the `map → odom` correction makes the pose jump, and why that is the filter working.
   - What the consumers should do: nav slowing down or waiting for a fix when the ellipse is
     large, Main not starting a precise task on a poor pose. Back to the opening puzzle.
8. **Why don't we use SLAM?** (short, a discussion): SLAM estimates the map and the pose together
   (landmarks, loop closure, the idea in one figure). Why a competition robot on a known field
   doesn't need it: the field and beacon positions are given by the rules, the pose must be in
   the game's own frame (SLAM's map frame is arbitrary), the field is small, symmetric and
   featureless, other robots move and block the view, and a known map turns the hard problem into
   the easier one this course solved. When SLAM is the right tool (unknown or changing places:
   warehouses, homes, outdoors), and the middle ground: localizing against a prebuilt map (AMCL
   on a SLAM-made map). Members argue the trade-off before the answer.

Timing: eight Parts fit the core only if Parts 1, 3 and 8 stay short; the budget goes to 2, 4, 6
and 7. Set it in `SESSION.md` when the page is reworked.

**Go deeper** (several items are full boxes, moved out of the core): the EKF Jacobian derivations
($\mathbf{F}, \mathbf{H}$) and a worked numeric step; Mahalanobis gating and outlier rejection, the maths;
the LiDAR beacon pipeline in full (gating blobs against predicted posts, geometry check,
trilateration by least squares with a 2-beacon fallback, heading from bearings, motion
compensation); homography and `solvePnP` projection equations
($\mathbf{H} \sim \mathbf{K}[\mathbf{r}_1\ \mathbf{r}_2\ \mathbf{t}]$) and how calibration
estimates $\mathbf{K}$ and distortion; on a ROS robot: the TF tree, quaternions, `map → odom → base_link`, the
`robot_localization` config with two EKFs, common practical failures; beyond EKF (Joseph form,
UKF); the particle filter (AMCL); filter consistency checks (NEES); depth cameras and lidar scan
matching (extended pages X1 and X2); tracking another robot (motion models, IMM, the idea); sensor
timing and synchronisation; SLAM in more depth (pose graphs and factor graphs, loop-closure
detection, lidar SLAM like Cartographer and slam_toolbox, visual SLAM like ORB-SLAM).

**Built:** `state-estimation/` (2026-12-05; revised 2026-12-13). It still follows the old
structure (system tour Part 1, beacon pipeline Part 3, TF Part 6) and must be reworked to the
structure above. Reusable as is: the simulator and its figures (`figs/gen_figs.py`, every path
inside the 3 × 2 m field), the 1D Kalman material and Walkthrough 1, the EKF matrix equations and
symbol table, the tangent-line figure, and the Go deeper boxes. Optional scripts stay in `code/`
(`beacon_assoc.py`, `trilat.py`, `cam_pose.py`, `kf1d.py`, `ekf_odom.yaml`); the page does not
depend on running them. Simulated results on 4 laps of a 1 m square: wheel odometry ends 28.4 cm
and −23.5° off; wheels+gyro EKF 6.4 cm (15.2 cm after a 10 cm push); global EKF under 1 cm.

**Why it matters:** everything downstream (nav, Main) trusts the pose estimate, and almost nobody
outside the localization group knows what its error bar means or what to do with it. This is also
the biggest gap in a CS background: CS courses rarely teach estimation. Without it, TF and filter
configuration is copy-paste.

## 5. Decision-Making, Planning and Control

**Title:** From Goal to Motion: Strategy, Behavior Trees and Control (從目標到動作：策略、行為樹與控制)

**Restructured 2026-12-13:** the club already knows where Main sits and what it talks to. The
value of this course is the theory under it that nobody outside Main (and few inside) has studied:
concurrency on a shared world model, behavior-tree semantics, actions and cancel, planning and
control. The tour of Main's parts shrinks to a short opening, and the page describes general
competition-robot structure, not how our Main is built. The drafted page (`decision-making/`)
needs its Part 1 cut down and its Main-specific wording generalized.

**Through-line:** a match lasts 100 seconds: what should the robot do next, where should it go,
how does it actually get there, and what should it do when that fails? Answered with the theory
behind each question, on a toy match small enough to run, then going beyond competition robots.

**Before the session:** a short form to gauge the room (used a mutex? read a BT XML? written a BT
node? know A*? tuned a PID?). Pitch the core at the median answer.

**Running example:** a toy match in simulation, written by us: a start signal, a match timer,
tasks worth points spread over a field, a rival robot, and actions that sometimes fail or never
return, run by a behavior tree (BehaviorTree.CPP). It has the shape most competition robots share
(receivers feeding a blackboard, a decision node, one subtree per task); no club code, file
names or parameter values appear.

**Core:**
1. **Opening: four questions, one toy match** (short): what to do next, where, how, and did it
   work. One diagram of the generic shape (receivers → blackboard → tree → actions to other
   nodes), stated as known, not taught; the toy match introduced. Straight on to Part 2.
2. **Threads and the blackboard: `std::lock_guard<std::mutex>`.** OS‑2
   Part 5 already taught the mechanism on a counter (data race vs race condition, `lock_guard`,
   "the lock covers the whole read-modify-write", deadlock): recap it in two minutes, don't
   re-teach it. New here: the same rule at the scale of a shared world model. Each receiver spins
   its own executor on a background thread and writes the blackboard, while the tree ticks on
   another thread, so two threads touch the same data (one diagram of the threads).
   - *Why give each receiver its own thread:* (OS‑2 Part 4 "Who turns the loop" teaches `spin_some`
     and the deep-queue lag on a small loop; here, only the match-scale version.) The tick loop (sleep, tick, repeat) holds the main
     thread for the whole match, and ROS callbacks run only when something spins their
     executor. Anything spun only from the main thread freezes once the match starts (show it
     with our own toy: a subscription on the engine's own node stops updating during the
     match). Three ways to keep data fresh, as a trade-off, not one right answer:
     | Option | Data | Locks | Cost |
     |---|---|---|---|
     | `spin_some` inside the tick loop, one thread | one tick old with a queue of 1 (`spin_some` takes one waiting message per subscription per call, so a deeper queue lags further) | none | a slow callback delays the tick, and the reverse |
     | one multi-threaded executor for all receivers | live | yes | harder to see what runs where |
     | one thread per receiver | live | yes | isolation; the blackboard becomes shared, so the rest of this note |
     Threads buy fresh data and isolation; the price is locking. The first option avoids the
     race entirely and may be enough at 100 Hz.
   - *Where the lock belongs:* with the data, shared by everyone who touches it. A mutex inside
     one node only coordinates code that locks it; writers in other nodes and threads never do.
     Rule: one lock per piece of shared data, taken by every thread that touches it. (And when
     everything touching the data runs on one executor thread, a lock changes nothing.)
   - *Three levels of safety, each needing the one before:*
     1. **No corrupted data (no data race).** BehaviorTree.CPP locks each blackboard entry for the
        length of one `get()` (copies the value out) or one `set()`. A reader always sees a whole
        value, old or new, never half of each. Only while everyone goes through `get`/`set`: a
        pointer kept after the lock is released, or a `shared_ptr` stored in the blackboard (the
        lock covers the pointer, not the object), is unprotected again.
     2. **No lost updates.** A read-modify-write done as a locked `get`, a change, then a locked
        `set` is two locked steps with a gap between them: two threads both read the old list,
        each changes one slot, and the second `set` erases the first change. The fix is one lock
        held across the whole read-modify-write: `getAnyLocked(key)` holds the entry's lock as
        long as the returned handle lives. It works only if **every** writer of that key uses it;
        one plain get-then-set anywhere brings the lost update back. Read-only code can keep
        using `get()`. Inside the locked section: keep it short, no publishing or waiting, and no
        `get`/`set` on the same key (the thread would wait for itself forever).
     3. **The right order: not promised by any lock.** A lock makes each update atomic, not
        ordered. Two updates to different slots are both kept; two updates to the *same* slot
        that disagree end with whichever thread came last. E.g. a mission check times out and
        guesses "side 2 OCCUPIED", and a late "put finished" from the firmware says EMPTY: which
        one is true is a rule in the game logic (a firmware report beats a timeout guess; reports
        from an earlier task are ignored), not something a mutex can decide.
   - *Demo (our own program, real BehaviorTree.CPP `Blackboard`; none of Main's code):* a 4-slot
     `side_status` list; a "firmware" thread and a "tree" thread, each marking slots.
     1. Framed as "OS‑2's counter again, one level up". Each thread uses `get()` then `set()`
        (each locked inside BT.CPP): run it and count;
        updates are lost on every run (many writes, or a short sleep between get and set, so
        the window is wide). Print one lost update as a trace: who read what, who wrote last.
     2. Every writer uses `getAnyLocked`: same run, no update lost.
     3. Both threads write the *same* slot with different values: run it several times; the
        final value changes from run to run although nothing is lost. Then add a game-logic rule
        (each update carries the task number and its source; a stale or weaker update is
        ignored) and the result is the same every time.
     Members then check their own code: which data does each lock protect, does every writer take
     it, does it cover the whole update, and what decides when two updates disagree?
   - *Why such code "works fine":* the unsafe window is a few microseconds and the writes are
     rare events (a task finishing, a timeout), so two threads almost never meet inside it; when
     they do, it looks like a sensor glitch, not a bug. Rare and misattributed is not the same as
     correct, which is why the demo widens the window until it fails every run.
3. **Behavior trees:** start with the simple idea and let it fail: the strategy as a state
   machine. It works for a few fixed phases (INIT → READY → START → END / ERROR), but every task,
   failure and check of the clock adds states and transitions until nobody can read it. The
   behavior tree is the answer. Then: ticks; Success / Failure / Running; sequence, fallback, reactive nodes,
   decorators (Repeat, Retry, Timeout); the blackboard; subtrees, and one tree per plan,
   starting side or robot (two robots with different jobs run different trees). Read the toy's mission loop (repeat: decide → do a task; each task a subtree:
   go there → command the mechanism → check), then ask what it is missing: recovery (fallbacks, retries, a timeout that means failure) and
   reacting to the match clock.
   - *On a robot box: the match timer.* When the time is up, everything stops: the tree, nav and
     the wheels. A robot that keeps moving after the end costs points.
4. **Asking another node to do something, and knowing if it worked** (kept short: one concept,
   one bug, one fix):
   - Why a topic is not enough (one paragraph, no section of its own); ROS 2 actions: goal,
     feedback, result, cancel, in one figure. No action-server or BT action node code in the core.
   - The bug: a grab check that returns success when its timeout runs out lets the robot
     "deliver" something it never picked up. A check that ends on a timer is not a check. One
     short tree excerpt and the toy's score, no second code block.
   - The fix in the tree: fail honestly, retry, then skip the task; one figure and a 3–5 line XML
     change.
   - Moved to Go deeper: writing a BT action node around a ROS 2 action (`RosActionNode`, ~10
     lines), cooperative cancel in detail, and testing the tree against mock subsystems.
5. **Choosing where to go:** a decision node scores every candidate target and picks the best
   (a priority queue). The course writes its own score in the toy, e.g. a distance term
   (exponential, L1 or L2), a preference for one side of the field, a rival penalty that falls
   off with distance (e.g. a Gaussian), and a hard cutoff when the rival is too close. Why
   multiply the factors (any zero kills the target) rather than add them. Greedy vs a fixed
   sequence vs planning a few steps ahead; replanning as the clock runs down. Beyond our robot:
   two robots sharing one field, and task allocation in a warehouse fleet (assignment, auctions).
   Then, briefly, how nav gets there ("Main picks the goal, nav plans the path"): the field as a
   graph, A* in one picture, costmaps and inflation. Part 6 follows that path.
6. **Following the path: control** (short, intuition first; no transfer functions):
   - *What members already know:* the club's STM32 tutorial teaches encoders, PID and mecanum
     kinematics. Our chassis firmware runs a **PI** loop on each wheel (P plus a clamped
     integral, no D) at 1 kHz from a timer interrupt, following the wheel speeds that inverse
     kinematics computes from `cmd_vel`. Recap it in minutes: why I removes the steady-state
     error, why the integral is clamped (windup), and why D is left out (it amplifies encoder
     noise).
   - *Following a path:* nav's controller turns the planned path into `cmd_vel` many times a
     second. Pure pursuit: chase a point a fixed distance ahead; too short a look-ahead weaves,
     too long cuts corners. Where Nav2's controller plugins fit, and why a robot may switch the
     controller between a fast and a careful profile depending on the task.
   - *A loop that runs late:* the same gains at a slower or jittery rate overshoot and shake
     (a small simulation; back to the scheduler in OS‑2).
   - *Beyond our robot:* cascaded loops (position → speed → current, the outer loop slower than
     the inner); MPC at a glance (plan a few steps ahead, apply the first, repeat), and why cars
     and drones use it; arm IK in one picture (where the motors must go for the hand to be
     somewhere).

**Code shown (course 05):** the toy match is a real program in `code/`; members run it and read
its output, and the page shows only excerpts. The tree's XML is the main code they read. Threads:
one small program in three versions, each shown as a 3–5 line highlighted change (locked
`get`/`set` → `getAnyLocked` → the game-logic rule), plus a printed trace; no new walkthrough
(OS‑2 has the interleaving one). Actions: one short XML change in the core; the BT action node (~10 lines) in Go deeper. Scoring: the score
function (~10 lines). Control: a Python simulation with plots; on the page only the PI loop
(5 lines) and pure pursuit's look-ahead (5 lines).

**Go deeper:** writing a BT action node around a ROS 2 action (`RosActionNode`), cooperative
cancel in detail, and testing the tree against mock subsystems (moved from Part 4); draining a deeper queue on one thread with `Executor::spin_all()` (inline box in Part 2); A* and costmaps in full (BFS → Dijkstra → A*, heuristics); sampling-based planners
(RRT) for arms and large spaces; goal-oriented and HTN planning (plans a solver finds vs trees
written by hand); inside Nav2's BT navigator; real-time scheduling (earliest deadline first,
rate-monotonic); startup as a state machine (choosing a plan, with a default when the plan
source is down; the readiness handshake, where every subsystem answers "are you ready?";
waiting for the start signal); stateless vs stateful code (where state belongs, where it hides); ROS 2
lifecycle nodes; control in more depth: stability and why some gains oscillate, MPC, arm IK
with more joints (numerical solvers, MoveIt), ros2_control, system identification.

**Built so far (2026-12-13, `decision-making/`; before the restructure above):** Parts 1–4 built with runnable C++ demos (`match_demo`) and verified against BehaviorTree.CPP 4.11.1 and Humble `rclcpp`. Part 2 includes the inline Go deeper box on `Executor::spin_all()`. Parts 5 and 6 (with mini series maps, conceptual SVGs for A*/costmap and pure pursuit, and TODO boxes for the scoring snapshot, late-loop simulation and arm IK sketch) and Part 7's Go deeper list are rough-drafted; worksheet extras (quizzes, Try-it, scoring/control code & plots, Take home, `SESSION.md` timings for Parts 5–6) wait for review and polish.

**Why it matters:** the decision layer is where every subsystem's failures land, so it decides
whether the robot scores when something goes wrong mid-match. Its hard parts (shared state across
threads, halting and cancel, checks that really check) are theory no other course covers, and
bugs there look like sensor glitches. The control Part
links the nav group's controller with the firmware's wheel loop, which members usually meet
separately.

## 6. Machine Learning

**Title:** Gradient Descent into Robotics (沿梯度墜入機器人)

A deep learning course, from the ground up. Its material is not what the club's groups use day to
day; it is what every member should have seen once. No through-line, running example or puzzle
(see "How each course is planned"). Basic terms and intuition, with real math where it pays off;
sources: CS231n and beyond. The research frontier (VLAs, world action models, continual learning)
is the last Part of course 07, which builds on this one.

**Core:**
1. **Classic ML:** linear regression fitted by least squares (and logistic regression in one
   line, as the bridge to a neuron in Part 4). The gradient introduced here: the vector of
   partial derivatives, one per weight, pointing uphill. Train / validation / test; overfitting
   and the bias–variance trade-off. (k-means and PCA are in Go deeper, to keep the Part short.) Open on something members can see: a curve fit
   that gets better on the training points and worse on new ones.
2. **The math deep learning speaks:** random variables and distributions, the Gaussian above
   all; expectation is an average (weighted by probability); variance; joint, marginal and
   conditional probability; Bayes' theorem with prior, likelihood and posterior (one worked
   example). Information in three steps: entropy (average surprise), cross-entropy (average
   surprise when you assume q but the truth is p), and KL divergence as the gap between them
   (not symmetric; never negative).
3. **Probabilistic models:** a model as a distribution over data. Maximum likelihood (ML): pick
   the parameters that make the data most likely; why the usual losses are negative
   log-likelihoods (squared error = Gaussian noise, cross-entropy = a categorical output).
   Maximum a posteriori (MAP): add a prior, and the prior is regularization (a Gaussian prior on
   the weights = L2 weight decay, shown in 2-weight space and on Part 1's degree-11 curve). Latent variables, with a mixture
   of Gaussians as the first example. Part 6 stands on this Part.
4. **Neural networks and backprop:** the neuron, layers and activations; softmax for classes;
   the network as one function with many parameters; gradient descent, mini-batches, learning
   rate and epochs. Backprop taught at **intuition level** in the core: the chain rule as "how
   much does nudging this weight change the loss" passed backward layer by layer, the error
   signal δ flowing backward through the same weights transposed (shown in a conceptual flow
   figure), the one-line recurrence in words plus the two compact equations, and why one backward
   pass gives every partial at roughly the cost of one forward pass. Vanishing gradients (ReLU vs
   sigmoid) and regularization in practice: weight decay, dropout, early stopping. Two-moons
   decision boundary (1-layer linear vs 3-layer ReLU). The full three-layer derivation and tiny
   numeric finite-difference check live in Go deeper.
5. **CNNs, RNNs and Transformers:** what each assumes about its input and why. CNN: convolution,
   weight sharing, pooling; image classification and detection (boxes, scores, non-max
   suppression). RNN: a hidden state carried through a sequence, and why long sequences are hard
   (vanishing gradients). Transformer: tokens and embeddings, attention as a weighted average
   whose weights come from the data, positions, and residual connections (why deep stacks still
   train); language models, and the vision transformer (an image as a sequence of patches). The
   basics of each and its major uses; no architecture zoo.
6. **Learning without labels: self-supervised and generative models:** encoder and decoder
   intuition (squeeze to a latent, rebuild from it); the autoencoder.
   - *Self-supervised learning in vision:* make the labels from the data itself. Contrastive
     learning (two views of one image should agree, other images should not: SimCLR); masked
     image modelling (hide most patches, rebuild them: MAE); self-distillation (DINO); and
     image–text contrast (CLIP), the bridge to the vision-language models of course 07. Why
     pretrained backbones beat training from scratch when labels are few.
   - *Generative models:* the VAE (Parts 2–3 pay off: a latent distribution and a KL term);
     autoregressive models in one line (GPT predicts the next token); flow matching (learn a
     velocity field that moves noise to data along straight paths) and diffusion (add noise step
     by step, learn to remove it), and how the two are related.
7. **Reinforcement learning, then deep RL:** start from Markov: a Markov chain (the next state
   depends only on the current one), then the Markov decision process (states, actions,
   transition probabilities, rewards). Return and discount; policy and value; the Bellman
   equation as intuition (a state's value = reward now + discounted value of where you go next);
   exploration vs exploitation; tabular Q-learning on a small grid. Then **deep RL**: when the
   table is too big, a network replaces it (DQN); policy gradient as "do more of what scored
   well", PPO by name. Imitation learning (behavior cloning) as the contrast: learn from
   demonstrations instead of rewards, which most of course 07's robot models do. Where RL works in
   robotics (legged locomotion trained in simulation, sim-to-real) and why it is hard (reward
   design, sample cost).

Seven Parts: the core will be tight even at 3.5 hours, so every Part stays at intuition level
(the full three-layer backprop derivation and numeric check live in Go deeper). If the draft runs
long, RNNs, self-distillation and policy gradient are the first candidates for Go deeper.

**Code shown (course 06):** small numpy scripts in `code/` that draw the figures (as State
Estimation does) and that members can rerun: the overfitting curve fit with and without an L2
penalty (ML vs MAP), Bayes and KL on two distributions, a three-layer network with hand-written
backprop checked against finite differences, convolution and attention on tiny arrays, 2D flow
matching or diffusion moving points from noise to a shape, value iteration and Q-learning on a
grid. Nothing that needs a GPU or a download; no detector is trained.

**Go deeper:** unsupervised classics: k-means and PCA; full three-layer backprop derivation and
finite-difference check; optimizers in full (momentum, Adam); normalization layers; GANs; the math of
diffusion in full (score functions, the noise schedule); actor-critic and PPO in full;
model-based RL; evaluation metrics. The club-facing side (detectors on the robot, deployment, data) is extended
page X3.

**Built so far (2026-12-13, `ml/`):** Parts 1–4 drafted (~87 min total in `SESSION.md`, leaving ~2 h 03 min for Parts 5–7), plus Walkthrough 1 (`walk/backprop.html`, 16 steps on the `net.py --check` 2→2→2→2 network: forward pass, loss, backward pass with δ and weight gradients, update, and 5-step loss drop, linked from Part 4). Parts 5–7 (CNNs/RNNs/Transformers, self-supervised & generative models including flow matching and diffusion, and RL/deep RL/imitation learning) and the remaining Part 8 Go deeper topics (GANs, diffusion math, actor–critic/PPO, model-based RL, metrics, X3) are rough-drafted with one conceptual SVG per Part and TODO boxes for the polish-pass numpy figures; worksheet extras (Take home additions, `SESSION.md` timings for Parts 5–7, numpy scripts for Parts 5–7) wait for review and polish. Native MathML throughout, no code/Try-it/"On a robot" boxes on the page. Scripts in `code/`: `fit.py`, `prob.py`, `models.py`, `net.py` (`8.69e-11` finite-difference check + two-moons 88.2% vs 98.5% test accuracy + 1-step/5-step GD check), `kmeans.py`, `pca.py`, plus the SVG pipeline (`svgplot.py`, `figures.py`, `put_figures.py`).

**Why it matters:** deep learning is where robotics is moving fastest, and members meet its terms
everywhere: in papers, in tools, in the next job. This course gives them the vocabulary and the
intuition, with enough math to read further on their own. Course 07's frontier Part assumes it.

## 7. Robot Software Landscape

**Title:** Robot Software Landscape (機器人軟體全貌); label: A View from Above the Stack (俯瞰整座 stack)

**Purpose (revised 2026-12-12):** courses 01–06 each go deep into one layer. This one gives what
none of them can: the robot as one system (what happens between the layers: timing, the firmware
boundary, safety, and the simulation and data tools around the stack) and robotics as a field (how
industry builds robots now, and where research is taking the stack). Members leave able to place
any robot, ours or industry's, on one map, to judge a system-level design choice, and to read
robot-learning news knowing what is new and what it costs.

**Through-line:** what happens between the layers, and where the whole stack is going.

**Running example:** none (see the exception above). The stack map from Part 1 is the picture
every Part returns to. The series-wide architecture diagram can serve as that map.

**Core** (six Parts, about 3.5 hours):
1. **The map, in one picture:** the shared series map (Sensors → Perception / State estimation →
   Decision → Planning → Control → Actuators), what runs under it (ROS 2 communication, Operating
   system, Computer hardware) and beside it (simulation, data, tooling), each box labelled with the
   course that taught it. A recap, not re-teaching. Different robots fill the boxes differently (a
   factory arm, a car, a single learned model).
2. **Between the layers: timing.** (Contracts between groups are course 05's.) A message carries
   the time it was measured; its age when it is used is what matters. Rate vs age (a topic can
   arrive at a steady 20 Hz and still carry data 0.37 s old); queues that make data
   stale, and keeping only the latest; what delay costs in centimetres; using the pose at the
   time of the measurement; clocks on two computers. Demo: a camera → detector → controller chain,
   measured with header stamps and `ros2 topic delay`, with a deep queue and with depth 1.
3. **The firmware boundary and safety:** MCU vs Linux computer (hard real-time loop vs soft timing),
   main loop vs RTOS, UART/CAN as protocols; serial bridge vs micro-ROS (a node on the MCU, an agent
   on the computer). What happens when the link drops or a node dies: watchdogs, stopping on silence,
   fail-safe defaults, and the hardware emergency stop. Demo: a fake MCU that stops the wheels after
   0.2 s without `cmd_vel`, with and without the watchdog.
4. **Simulation:** what a simulator gives you and leaves out (Gazebo and Isaac Sim by name);
   the sim-to-real gap and domain randomization; data as the bottleneck (with one sentence noting
   that a recorded bag lets you replay a bug; rosbag itself is dropped since members already know
   it), leading into Parts 5 and 6.
5. **Industry now:** how real companies fill Part 1's map (factory robot arms, warehouse AMRs,
   self-driving cars, humanoids), the shift from modular stacks to hybrid learned end-to-end
   parts, trends (data as the bottleneck, teleop data collection, sim-to-real RL), and what this
   means for a student's skills. Exercise: draw the stack of a real robot, guess its failure
   modes, map job roles to layers.

6. **The research frontier** (builds on course 06): robot foundation models and VLAs
   (vision-language-action: π0, Gemini Robotics, GR00T); world models and world action models
   (WAM: predict what happens next, then act), in pixel vs latent space (JEPA); continual
   learning (keep learning after deployment without forgetting what was learned before). Then
   **adapting a big pretrained model to your robot**, compared side by side on what is trained,
   GPU memory, data needed and risk:
   - *Use it as is* (zero-shot, or just prompting a VLA).
   - *Freeze the backbone*, train only a new head (linear probing): cheapest, least flexible.
   - *Parameter-efficient fine-tuning*, mainly **LoRA**: the original weights stay frozen, and a
     small low-rank update (a few % of the weights) is learned beside them; also adapters. Close
     to full fine-tuning at a fraction of the memory; the adapter is a small file you can swap.
   - *Full fine-tuning*: every weight trained; the most flexible and the most expensive, and it
     can forget what the model knew before (catastrophic forgetting, the problem continual
     learning works on).
   Rule of thumb: little data or a small GPU → freeze or LoRA; lots of data and compute → full
   fine-tuning. Like Part 5, this goes stale fastest: check every name against the latest
   papers before each session.

**Code shown (course 07):** two small standalone demos in `code/`, run in `dit-course`:
`pipeline.launch.py` (message age through a camera → detector → controller chain) and the watchdog
pair (`driver.py`, `fake_mcu.py`).

**Go deeper:** a reading list per layer; the standard ROS 2 frameworks per layer (Nav2,
ros2_control, MoveIt, robot_localization).

**Built so far (2026-12-13, `landscape/`):** Parts 1–5 complete (with the shared series map in Part 1 only, Parts 3–5 aligned to the series map's box names, and `得分物件` in Chinese). Part 6 (VLAs, world models/WAMs with pixel vs latent JEPA SVG, continual learning, four adaptation methods including LoRA + TODO box for the adaptation figure) and Part 7 Go deeper (standard ROS 2 frameworks per layer + reading list per layer) are rough-drafted; worksheet extras (Part 6 quizzes, polish figure for LoRA/adaptation, final `SESSION.md` timings) wait for review and polish.

**Why it matters:** the system view and the field view that no single-layer course gives.
Afterwards a member can place any subsystem, ours or industry's, on one map, see where their work
fits, and follow where the field is going. Best taught last. Parts 5 and 6 go stale fastest:
refresh them each year.

---

## Extended pages (self-study, no live session)

Added 2026-12-08. Material a member wants after a course, that the live sessions can't fit or that
is too new for us to teach live. Same worksheet format and look as a course (`_template/`,
bilingual, examples run in `dit-course` with real output, rendered and checked), with these
differences:

- No live session, so no `SESSION.md`, no puzzle required, and no time budget. Each Part should
  still make sense read on its own, in one sitting.
- Each page says up front which course it follows, and what to know before reading.
- On the home page they sit in their own section, "Extended reading" (延伸閱讀), not in the course
  grid or the schedule.

### X1. Cameras and Depth (follows State Estimation)

**Title:** How a Camera Measures: Calibration, Markers and Depth (相機怎麼量東西：校正、標記與深度)

**Through-line:** State Estimation used a camera as a sensor with a known model. How good is that
model, how do you make it good, and how does a camera measure distance at all?

**Running example:** real images of a printed checkerboard and ArUco marker, and a depth image,
processed with OpenCV (added to the image for this page).

**Parts:**
1. **Motivation:** the same marker, seen near the edge of the image, gives a pose several
   centimetres off; straight lines in the image bend. Answered in Part 3.
2. **From pixel to ray:** the pinhole model again; intrinsics (focal length, principal point) as
   numbers you can measure.
3. **Distortion and calibration:** why lenses bend lines; checkerboard calibration, run for real;
   reading the reprojection error.
4. **Markers:** ArUco and solvePnP, run for real; how the error grows with distance and angle.
5. **Depth:** stereo and disparity, and why depth error grows with distance squared; depth
   cameras (stereo, structured light, time of flight) and where each fails (sunlight, black or
   shiny surfaces).
6. **Point clouds:** a depth image becomes 3D points; aligning depth to colour; what a depth
   camera publishes in ROS.

**Further:** calibrating several cameras together; hand-eye calibration; rolling shutter; time
synchronisation between camera and robot.

### X2. SLAM (follows State Estimation; X1 helps for visual SLAM)

**Title:** Drawing the Map While Lost in It: SLAM (邊迷路邊畫地圖：SLAM)

**Through-line:** State Estimation knew the field. What if the robot has to build the map itself,
from what it sees, while it doesn't yet know where it is?

**Running example:** a 2D lidar robot in a small simulated room (numpy).

**Parts:**
1. **Motivation:** a robot drives one loop around a room; where it returns, the map shows every
   wall twice, slightly bent. Answered in Part 5.
2. **Lidar:** what a scan is; the `LaserScan` message.
3. **Scan matching:** ICP in a small 2D simulation, and why it drifts like odometry.
4. **Maps:** occupancy grids (each cell a probability); how they become Nav2's costmaps (back to
   course 05).
5. **SLAM:** estimating the pose and the map together; the pose graph and loop closure (the
   motivation's answer).
6. **In practice:** slam_toolbox and Cartographer; saving a map, then localizing in it (AMCL, back
   to State Estimation); visual SLAM (ORB‑SLAM) at a glance.

**Further:** bundle adjustment; particle-filter SLAM; place recognition; learned maps (NeRF,
Gaussian splats).

### X3. ML Beyond the Session (follows ML with Robotics)

**Title:** More Gradient Descent: What the ML Session Left Out (再往下降一點：ML 課沒講完的)

**Through-line:** course 06 teaches deep learning in general. This page is the part the club
uses: getting a detector onto the robot, in time to act on it, and making it good.

**Candidate Parts:**
1. **A detector on the robot:** a small detector run on camera images; deployment with ONNX /
   TensorRT, quantization, CPU vs GPU and why a robot carries a Jetson-class computer; latency vs
   FPS: why a 30 FPS model with 200 ms latency is a problem in a control loop. (Turning a
   detection into a position in the world is camera geometry, taught in State Estimation.)
2. **Data:** collecting and labelling; train / validation / test splits that don't leak;
   augmentation; training on simulated data.
3. **Measuring a model:** precision, recall, mAP; confusion matrices; finding what it fails on.
4. **Beyond boxes:** segmentation, keypoints and pose, depth from one image.
5. **Learning to act, hands-on:** imitation learning; diffusion policy, the idea in pictures.
6. **Adapting big models in practice:** LoRA on a small model, and what it costs.

### X4. Debug Clinic, self-guided (any time after OS‑2)

**Title:** Debug Clinic: the Scientific Method for Broken Robots (除錯診所：修壞掉機器人的科學方法)

Planned first as a live workshop, then parked (2026-12-08): nobody on the teaching side has run
one. As a page, it works without an expert in the room: each case is a broken workspace in the
repository that a member fixes alone, with hints that open one at a time.

**Through-line:** a method, not a list of fixes: reproduce, read the error, narrow it down, check
one assumption at a time.

**Cases:** build errors (compiler and linker), wrong QoS, a deadlocked executor, bad TF, a crash,
a node that won't stop. Tools picked up along the way: reading compiler/linker errors, colcon,
gdb, `strace`, `ros2 doctor`, `ros2 topic info -v`, rosbag replay. Each case: the symptom, how to
reproduce it, hints in order, then the fix and the general lesson.

Faults are written for the clinic; never reuse anything from the recruiting exam.

**Why it matters:** debugging is learned by doing, not from slides; it's the skill that makes a
member productive on the team.
