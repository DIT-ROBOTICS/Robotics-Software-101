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
| ML with Robotics | vision's detectors on the robot computer | modern deep learning and robot learning |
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
- **Core:** six Parts, about 3 hours (OS‑1 has seven: it opens with a short computer-architecture
  intro that every later course relies on; Decision-Making, Planning and Control has seven: its
  last Part is control). Part 1 is always a puzzle: something goes wrong in the
  running example, members guess why, and the rest of the session explains it. Puzzles stay
  candidates until they are reproduced in the container.
- **Go deeper:** ideas that take longer to sink in, for after the session.
- **Why it matters:** why a member should spend 4 hours on it.

And every course keeps the balance above: at least one Part or box that goes beyond our robots.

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
Part 5's deadlock. Each has a full, commented reference program in `os2_demo/src/ref/`. The
presenter decides per room whether to teach a recap or pass over it quickly.

**Core:** six Parts. No computer-architecture Part: OS‑1 Part 2 already gives the picture
(instructions, registers, the four memory levels), and the time goes to scheduling instead.
1. **Puzzle:** a slow callback keeps a fast one waiting, so a teammate puts each callback in its
   own callback group and switches to a multi-threaded executor. Now the counter they share comes
   out wrong: "expected 200000, got 121097", a different number every run. (Reproduced
   2026-12-10: the executor swap alone is safe, 5 of 5 runs gave 200000, because callbacks with no
   group share the node's default mutually exclusive group; with one group each, 6 of 6 runs lost
   updates, 121k–171k.)
2. **Virtual memory:** every process gets its own address space; pages; why a bad pointer is a
   segfault in your process and not a corrupted neighbour. Shared memory between processes: how
   DDS can pass large messages without copying (and why containers set `ipc: host`).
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
6. **Interrupts and devices:** one idea: how a byte gets from the UART to your node. Polling vs
   interrupts vs DMA; the interrupt on the MCU side, the driver and `read()` on the Linux side
   (`/proc/interrupts`). Exceptions in one paragraph, linked back to Part 2's segfault. A short
   box: the same ideas on an MCU with an RTOS (tasks, priorities, timer interrupts; FreeRTOS),
   linked back to Part 3's priorities.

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
races between timers and subscriptions) are hard to reason about without this model, and "why is
my loop late on the robot?" starts from the scheduler. It is also the bridge to firmware:
interrupts and device I/O are where Linux meets the MCU.

**Built (2026-12-10, `os-2/`):** two recaps (ROS 2 C++ + executors and callback groups before
Part 1; services and clients before Part 5), Parts 1–6, Go deeper (gdb, `std::atomic`, lock order
and priority inversion, PREEMPT_RT, cache lines, OOM), Walkthrough 1 (`walk/counter-race.html`:
`counter++` as load/add/store on two cores, then the mutex). Code: `os2_demo` (ROS) and `c/`
(plain C/C++, `make`). Deadlock example is `ask_blocking` (C++), fixed by the recap's `add_client`.
Polling vs blocking is measured with `reader.c` on a named pipe; `/proc/interrupts` is read on the
host (Docker hides it). The image gained `gdb`. Core with quick recaps: about 3 h 25 min.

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

**Through-line:** where is the robot? Every sensor gives a wrong answer, each in its own way;
combining them gives a better one, and knowing *how* wrong is half the job.

**Running example:** a 2D robot simulated in a short Python script, with wheel odometry, an IMU,
range readings to fixed beacons and a camera that sees a marker, plotted against the true path.

**Core:**
1. **Puzzle:** the robot drives a square and stops where it started, but odometry says it is
   43 cm away after four laps, and every lap is worse.
2. **Frames and transforms:** a 2D pose; rotating and translating; composing transforms; what TF
   computes and why frames form a tree (map, odom, base, sensors, camera). Quaternions only as
   far as reading them.
3. **Odometry:** dead reckoning from wheels and the IMU; why small errors grow without bound.
   Odometry is forward kinematics (wheel speeds → robot motion); the inverse, from `cmd_vel` to
   wheel speeds, is in the club's STM32 tutorial.
4. **Uncertainty:** noise, the Gaussian, covariance drawn as an ellipse; the Bayes filter idea:
   predict (uncertainty grows), then update (it shrinks).
5. **Kalman filter:** worked through in 1D; then the EKF as the same idea for the 2D pose,
   fusing odometry, IMU and beacons (the idea and the robot_localization-style setup, not the
   matrix algebra).
6. **Absolute fixes: beacons and cameras:** finding the robot from beacon distances
   (trilateration, the same idea as GPS); a camera as a sensor: the pinhole model, intrinsics and
   calibration, and a known marker (ArUco) giving a pose through solvePnP. Each fix goes into
   the filter from Part 5.

**Go deeper:** a particle filter as the other approach (AMCL is one); depth cameras and lidar
scan matching (extended pages X1 and X2); tracking another robot (motion models and switching between them: IMM, the
idea); rejecting outliers (gating); sensor timing and synchronisation; SLAM, the idea not the
math.

**Built:** `state-estimation/` (2026-12-05), one seeded Python simulator (`code/sim.py`, numpy
only) behind every number and figure. The puzzle is 4 laps of a 1 m square: odometry ends 43 cm
and 29° off (2% track-width error plus random slip). Part 5 fuses wheels and gyro (the
`robot_localization` setup); beacons and the camera go into the same filter in Part 6, where the
answer to the puzzle is shown. The camera is taught with the pinhole model and a marker of known
size (`camera.py`); ArUco and solvePnP are explained, not run (no OpenCV in the image). Go deeper
adds running the real `robot_localization` on the simulator. Walkthrough: one 1D Kalman filter,
step by step.

**Why it matters:** this is the theory behind the localization group, and the biggest gap in a CS
background: CS courses rarely teach it. Without it, TF and Nav2 configuration is copy-paste.
Everything downstream (nav, main) trusts the pose estimate.

## 5. Decision-Making, Planning and Control

**Title:** From Goal to Motion: Strategy, Behavior Trees and Control (從目標到動作：策略、行為樹與控制)

**Through-line:** a match lasts 100 seconds: what should the robot do next, where should it go,
how does it actually get there, and what should it do when that fails? Answered by taking apart
how our main group's software is built, then following the path down to the wheels, then going
beyond both.

**Running example:** a toy match in simulation, written by us: a start signal, a match timer,
tasks worth points spread over a field, a rival robot, and actions that sometimes fail or never
return, run by a behavior tree (BehaviorTree.CPP). Its shape copies Main's (startup, receivers
feeding a blackboard, a decision node, one subtree per task), but no Main code, file names or
parameter values appear: diagrams and trees are simplified and drawn by us.

**Core:**
1. **Puzzle:** a grab fails, but the step that checks it returns success when its timeout runs
   out, so the robot "delivers" something it never picked up, and keeps going as if all is well.
   (A real failure mode: a check that ends on a timer is not a check.) Answered in Part 5.
2. **What Main is for:** the integrator. One diagram of its parts: a startup node, the BT
   engine, receivers (camera, localization, firmware, game info) writing to the blackboard as the
   world model, a decision node, and task subtrees. The contracts with nav, vision and firmware
   (actions, services, topics), and why Main is where every group's failures land.
   **Threads inside Main, and `std::lock_guard<std::mutex>`** (Main 2026 uses it often). OS‑2
   Part 5 already taught the mechanism on a counter (data race vs race condition, `lock_guard`,
   "the lock covers the whole read-modify-write", deadlock): recap it in two minutes, don't
   re-teach it. New here: the same rule at the scale of a shared world model. Each receiver spins
   its own executor on a background thread and writes the blackboard, while the tree ticks on
   another thread, so two threads touch the same data (one diagram of Main's threads).
   - *Why give each receiver its own thread:* the tick loop (sleep, tick, repeat) holds the main
     thread for the whole match, and ROS callbacks run only when something spins their
     executor. Anything spun only from the main thread freezes once the match starts (show it
     with our own toy: a subscription on the engine's own node stops updating during the
     match). Three ways to keep data fresh, as a trade-off, not one right answer:
     | Option | Data | Locks | Cost |
     |---|---|---|---|
     | `spin_some` inside the tick loop, one thread | at most one tick old | none | a slow callback delays the tick, and the reverse |
     | one multi-threaded executor for all receivers | live | yes | harder to see what runs where |
     | one thread per receiver (Main's choice) | live | yes | isolation; the blackboard becomes shared, so the rest of this note |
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
3. **Startup as a state machine:** INIT → READY → START → END / ERROR; choosing a plan (with a
   default when the plan source is down); the readiness handshake (every subsystem answers "are
   you ready?"); waiting for the start signal; the match timer and stopping everything. ROS 2
   Where state machines work (a few fixed phases) and why they explode when used for the
   strategy itself.
4. **Behavior trees:** ticks; Success / Failure / Running; sequence, fallback, reactive nodes,
   decorators (Repeat, Retry, Timeout); the blackboard; subtrees, and one tree per plan,
   starting side or robot (two robots with different jobs run different trees). Read a simplified version of Main's mission loop (repeat: decide → take →
   decide → flip → decide → put; each task a subtree: dock → command the firmware → check), then
   ask what it is missing: recovery (fallbacks, retries, a timeout that means failure) and
   reacting to the match clock.
5. **Asking another node to do something, and knowing if it worked:** ROS 2 actions (goal,
   feedback, result, cancel) wrapped as BT action nodes; halting a running node; waiting a fixed
   time vs checking with a sensor (the puzzle's answer); timeouts, retries, fallbacks. Testing
   the tree against mock subsystems before the real robot exists.
6. **Choosing where to go:** a decision node scores every candidate target and picks the best
   (a priority queue). The course writes its own score in the toy, e.g. a distance term
   (exponential, L1 or L2), a preference for one side of the field, a rival penalty that falls
   off with distance (e.g. a Gaussian), and a hard cutoff when the rival is too close. Why
   multiply the factors (any zero kills the target) rather than add them. Greedy vs a fixed
   sequence vs planning a few steps ahead; replanning as the clock runs down. Beyond our robot:
   two robots sharing one field, and task allocation in a warehouse fleet (assignment, auctions).
   Then, briefly, how nav gets there ("Main picks the goal, nav plans the path"): the field as a
   graph, A* in one picture, costmaps and inflation. Part 7 follows that path.
7. **Following the path: control** (short, intuition first; no transfer functions):
   - *What members already know:* the club's STM32 tutorial teaches encoders, PID and mecanum
     kinematics. Our chassis firmware runs a **PI** loop on each wheel (P plus a clamped
     integral, no D) at 1 kHz from a timer interrupt, following the wheel speeds that inverse
     kinematics computes from `cmd_vel`. Recap it in minutes: why I removes the steady-state
     error, why the integral is clamped (windup), and why D is left out (it amplifies encoder
     noise).
   - *Following a path:* nav's controller turns the planned path into `cmd_vel` many times a
     second. Pure pursuit: chase a point a fixed distance ahead; too short a look-ahead weaves,
     too long cuts corners. Where Nav2's controller plugins fit, and why Main may switch the
     controller between a fast and a careful profile depending on the task (back to Part 4: the
     choice goes through the blackboard).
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
(OS‑2 has the interleaving one). Actions: one BT action node (~10 lines). Scoring: the score
function (~10 lines). Control: a Python simulation with plots; on the page only the PI loop
(5 lines) and pure pursuit's look-ahead (5 lines).

**Go deeper:** A* and costmaps in full (BFS → Dijkstra → A*, heuristics); sampling-based planners
(RRT) for arms and large spaces; goal-oriented and HTN planning (plans a solver finds vs trees
written by hand); inside Nav2's BT navigator; real-time scheduling (earliest deadline first,
rate-monotonic); stateless vs stateful code (where state belongs, where it hides); ROS 2
lifecycle nodes; control in more depth: stability and why some gains oscillate, MPC, arm IK
with more joints (numerical solvers, MoveIt), ros2_control, system identification.

**Why it matters:** this is the main group's subject, and no other course covers it. Main is
where every subsystem's failures land, so it decides whether the robot scores when something
goes wrong mid-match. Members of other groups learn what Main expects from them; members of Main
see their own structure from above, and what a stronger version would add. The control Part
links the nav group's controller with the firmware's wheel loop, which members usually meet
separately.

## 6. Machine Learning with Robotics

**Title:** Gradient Descent into Robotics (沿梯度墜入機器人)

Basic terms and intuition; sources: CS231n and beyond.

**Through-line:** from pixels to something the robot can act on: a detection it can trust, in
time to use it, and where learning goes beyond detection.

**Running example:** a small object detector: fine-tune it, run it on camera images, and time the
whole chain. (Turning a detection into a position in the world is camera geometry, taught in
State Estimation.)

**Core:**
1. **Puzzle:** the model scores 95 % on its validation set but misses the object on the robot,
   or finds it after the robot has already moved on.
2. **Neural networks and the training loop:** loss, gradients, train / validation / test;
   overfitting, and why the puzzle's 95 % lied.
3. **CNNs and detection:** convolution; what YOLO outputs (boxes, scores, non-max suppression).
4. **Deployment:** ONNX / TensorRT, quantization, CPU vs GPU (taught here: OS‑2 has no hardware Part) and why a
   robot carries a Jetson-class computer; latency vs FPS: why a
   30 FPS model with 200 ms latency is a problem in a control loop.
5. **Beyond CNNs:** Transformers; one slide each on RNN, self-supervised learning, generative
   models (autoregressive, diffusion).
6. **Learning to act:** robot learning now: reinforcement learning, diffusion policy, VLAs (π0,
   Gemini Robotics, GR00T); world (action) models, pixel vs latent space, JEPA. Then **adapting a
   big pretrained model to your robot**, compared side by side on what is trained, GPU memory,
   data needed and risk:
   - *Use it as is* (zero-shot, or just prompting a VLA).
   - *Freeze the backbone*, train only a new head (linear probing): cheapest, least flexible.
   - *Parameter-efficient fine-tuning*, mainly **LoRA**: the original weights stay frozen, and a
     small low-rank update (a few % of the weights) is learned beside them; also adapters. Close
     to full fine-tuning at a fraction of the memory; the adapter is a small file you can swap.
   - *Full fine-tuning*: every weight trained; the most flexible and the most expensive, and it
     can forget what the model knew before (catastrophic forgetting).
   Rule of thumb: little data or a small GPU → freeze or LoRA; lots of data and compute → full
   fine-tuning. (The detector in the running example is small enough to fine-tune fully.)

**Go deeper:** collecting and labelling data; augmentation; evaluation metrics (mAP); training
on simulated data. These grow into the extended page X3.

**Why it matters:** the vision group uses detection models directly, and learning is where the
field is moving fastest. Deployment is the part that decides whether a model is usable on the
robot, and it's rarely taught.

## 7. Robot Software Landscape

**Title:** Robot Software Landscape (機器人軟體全貌); label: A View from Above the Stack (俯瞰整座 stack)

**Through-line:** one robot, end to end: follow one action from the sensor reading to the motor
and back, then place every part (and industry's robots) on the same map.

**Running example:** a typical competition robot drawn layer by layer, and the trace of one
scoring action through it.

**Core:**
1. **Puzzle:** the robot misses one scoring action. Five layers could be to blame: which one, and
   how would you tell?
2. **Anatomy of a robot stack:** sense → perceive → estimate → decide → plan → control →
   actuate, plus middleware, simulation, data and tooling. The hardware at each end: sensors
   (encoders, IMU, lidar, cameras) and actuators (DC and brushless motors, servos, steppers,
   motor drivers), and what each is good and bad at.
3. **Each layer in turn:** the problem, inputs and outputs, classical vs learned methods,
   failure modes, standard tools; which earlier course covered it.
4. **The firmware boundary and safety:** MCU vs Linux computer, main loop vs RTOS, UART/CAN as
   protocols; micro-ROS: a node on the MCU, an agent on the computer. What happens when the link
   drops or a node dies: watchdogs, stopping on silence, the emergency stop.
5. **Simulation and data:** simulation and sim-to-real; logging and replaying runs (rosbag).
6. **The real world now:** self-driving (modular vs end-to-end), warehouse AMRs, humanoids, robot
   foundation models; trends (data as the bottleneck, teleop data collection, sim-to-real).
   Exercise: draw the stack of a real robot, guess its failure modes, map job roles to layers.

**Go deeper:** a reading list per layer.

**Why it matters:** this is the course that ties the others together. Afterwards a member can
place any subsystem, ours or industry's, on one map and see where their work fits. Best taught
last. The industry section goes stale fastest: refresh it each year.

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

**Through-line:** the live session gets a detector onto the robot. This page is what comes next:
making it good, and the other kinds of model a robot uses. Final list of Parts to be fixed when
course 06 is planned in detail, so the two don't overlap.

**Candidate Parts:**
1. **Data:** collecting and labelling; train / validation / test splits that don't leak;
   augmentation; training on simulated data.
2. **Measuring a model:** precision, recall, mAP; confusion matrices; finding what it fails on.
3. **Beyond boxes:** segmentation, keypoints and pose, depth from one image.
4. **Transformers in more depth:** attention by hand on a tiny example; vision transformers.
5. **Learning to act, hands-on:** reinforcement learning on a tiny problem; imitation learning;
   diffusion policy, the idea in pictures.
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
