# Session plan: OS‑1, Files and Processes ("Ctrl+C Is Not Enough")

For the presenter. Members never see this file: the worksheet shows no times. (The repo is public,
so anyone can still read it on GitHub. Keep it to timing and teaching notes.)

The session is about 4 hours. The core below is about 3 h 40 min, which leaves a little room for breaks and questions: see "If time runs short" before the session. Have the container running before the session starts (see "Before the session").

| Part | Time | What happens |
|---|---|---|
| 1 · You stopped it. It's still running. | 25 min | Start with what a process is: recipe and cooking, then `sleep 1000` in T1 and T2, `ps` in T3, `kill` one of them. Many members have never seen this; go slowly and let them type it. Then the puzzle. Say first that Ctrl+C is the normal way, and that the puzzle is the day T1 is out of reach (a start-up script, a teammate's tmux, a dropped SSH session). Then run it live: launch in T1, `ps` and `kill` in T2, then `ros2 node list`. Point at the PPID column changing to 1. Everyone writes down a guess. |
| 2 · Inside the computer | 15 min | CPU, cores and registers; the four levels and the figure of where each one is. The kernel as the one who shares it all. |
| 3 · A node is a process | 35 min | The program-to-process figure. Ask the room what a shell is before showing the answer. Compile and run `tiny_shell.c` live, then trace its PIDs with the room; many members have never seen `fork`. Then `ps --forest` on the launch. Pipes and redirection: start from `ls … | grep rclcpp`, which most have typed already, then the three channels and the figure, then `monitor.py > file` (the file stays empty: node logs go to 2), `&>`, and end on `ros2 launch … |& tee`. Don't explain `2>&1`; just say it is the long spelling. Show the same processes from the host. Quiz cards. |
| 4 · Stopping a process: signals | 45 min | Signal table. Walkthrough 1 on the projector: before each step, ask the room what happens next (about 20 min). Go back to the guesses from Part 1. `loop_driver`: the bare `except:` and its fix. The `docker stop` box: walk through its outputs on the page, don't run it. |
| 5 · Daemons | 40 min | SSH drop kills everything. Going to the background: run `heartbeat.c` live, close the terminal, show it still beating, then `kill` it. tmux survives (show the before/after trees). Stale `ros2 node list`. `docker exec` keeps running after the client is gone. |
| 6 · Who may touch this file | 15 min | Read `ls -l` and `ls -lL` on `/tmp/mcu` together. Permission denied as `member`, then `usermod -aG dialout`. The root-owned `build/` folder. Privileged containers box. |
| 7 · Code you didn't compile | 20 min | `ldd`, then the same program with `env -i`; `install/setup.bash` sources ROS too. The three variables. Overlay order with `ros2 pkg prefix`. The "when to source again" grid: ask the room each row before showing it. Plugins: one sentence, the rest is for reading. |
| Try it 1 | 10 min | Permission denied, then `ldd` and `env -i`. |
| 8 · Go deeper | 10 min | Teach only the udev box (a stable device name) and the systemd box (starting at boot). Skip the others: zombies and `--init`, strace, permission bits, top; they stay on the page for reading. |
| Take home | 5 min | Members tick the list; ask two of them to explain one item each. |

Core total: 3 h 40 min, not counting breaks and questions.

## Presenting

Show the worksheet itself on the projector and scroll it; members follow on their own laptops.
K toggles a laser pointer, on the worksheet and in the walkthrough.

## Before the session

Ask everyone to do the one-time setup on the home page ("Before you start") at home: the build
downloads about 1 GB and can't happen on the room's Wi‑Fi. Then check, from the top of the repo:

```bash
git pull
cd os-1/code
docker run -it --rm --name dit -v "$PWD":/code dit-course bash
which tmux fuser strace gcc
```

## Notes

- PIDs on the page come from our runs; yours will differ. Say so once, in Part 1.
- `pkill -f` matches your own shell if the pattern appears in its command line. Use
  `pkill -f '^python3 /code/'`, as the worksheet does.
- `stop_signal: SIGINT` vs the `kill -INT` quiz: both reach only the launcher. `ros2 launch`
  forwards SIGINT to its nodes only when it has no terminal (`--noninteractive` defaults to
  `not sys.stdin.isatty()`). Checked 2026-12-05: compose without a tty stops in 0.5 s, exit code −2;
  with `tty: true` it takes 5.7 s and ends in SIGTERM.
- Part 4's "Measured on our robot" box (collapsed): the club's Nav2 container, tested 2026-12-23.
  As it was (PID 1 = bash because of `| tee`): exit 137, no shutdown lines. With `exec`,
  `--noninteractive`, `stop_signal: SIGINT`: every node deactivates, but the container process
  hangs, the launcher escalates to SIGTERM, and Docker still SIGKILLs at 10 s. Without
  `stop_signal`: ignored again. Open the box on the projector if the room asks "does this
  happen on our robot?". Why the container hangs is not known yet.
- Ctrl+C in Humble prints a `KeyboardInterrupt` traceback for every Python node. It is normal;
  say so before it scrolls past.
- If time runs short (it will, unless the room is quick): move Try it 1 to
  homework, tell Part 2's "On a robot" box instead of reading it, and leave Part 8 for reading.
  That brings the core to about 3 h 15 min. Part 5 is the longest Part; if it still runs over, skip "The ROS 2 daemon
  remembers". Keep walkthrough 1 and the tmux
  before/after.
- The walkthrough is in both languages: press L to switch.
