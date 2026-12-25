# Session plan: OS‑2, Memory, Concurrency and Devices ("Below the Node")

For the presenter. Members never see this file: the worksheet shows no times. (The repo is public,
so anyone can still read it on GitHub. Keep it to timing and teaching notes.)

The session is about 4 hours. With both recaps taught quickly, the core below is about 3 h 35 min,
which leaves a little room for breaks and questions: see "If time runs short" before the session.

| Part | Time | What happens |
|---|---|---|
| Recap · ROS 2 C++ you will read today | 10–25 min | Decide per room: a quick pass (10 min: the parts table, then the three-row executor table and the figure) or teach it (25 min: run `node_basics` and `executors single` / `groups` live). Either way, read the "more threads alone change nothing" line out loud; Part 4 builds on it. |
| 1 · Made faster, now it counts wrong | 20 min | The kitchen and cooks, then `ps -T` on the running `executors groups`. Run `counter` twice, then `counter_parallel` three times live: let the room see the number change. Everyone writes down a guess. |
| 2 · Virtual memory | 15 min | `make` in `/code/c` first. `./addr` live: ask the room how one address can hold two values before the cinema seats. `./crash` and `echo $?`, linking back to OS‑1's signals. Shared memory in one sentence (DDS, `ipc: host`); pages, the figure and `/dev/shm` are in Go deeper now. Quiz cards. |
| 3 · Threads and the scheduler | 35 min | The three-row figure: ask which scheme the room would pick before showing the trouble column. Fair share and `chrt` in words. Then the four `late` runs live, asking for a prediction before each; the `nice -n 19` run is the surprise. Clean up with the `pkill` line. The MCU box. |
| 4 · The executor | 30 min | The loop figure; point at step 2. Then the puzzle half explained, `counter_one_group`, and the rule. The emergency-stop box. Then "Who turns the loop" (10 min): the four-row table, then run `own_loop none` and `own_loop some` live; ask the room why `none` prints nothing before showing the fix. Show `deep` and `all` from the page. |
| Recap · Services and clients | 5–10 min | Run `add_server` and `add_client` side by side. End on "remember that if": Part 5 needs it. |
| 5 · Sharing memory safely | 55 min | `./race` three times. Walkthrough 1 on the projector (about 15 min): before step 6, ask "what does B load?". Data race vs race condition: keep it to the two bullets. `race_mutex` and the `time` comparison. The rules. `counter_mutex` / `counter_local`. Then the deadlock live: run `ask_blocking`, press Ctrl+C, show it survives, `kill -KILL`. Go back to the guesses from Part 1. Then how a lock is built (10 min): ask "how would you write `lock()`?" before showing test-and-set; `./race_spin`; `time ./hold mutex` vs `time ./hold spin`, pointing at `user`. |
| 6 · Interrupts and devices | 30 min | The parcel. `reader poll` vs `reader block` live (two terminals: one for `sender.sh`); point at `sys`. `/proc/interrupts` on the presenter's laptop, not in the container. The UART figure. The Beyond Linux box in words: super loop, FreeRTOS, the interrupts-off critical section and mutex vs binary semaphore, micro-ROS. |
| 7 · Go deeper | 5 min | Say what each box is for. |
| Take home | 5 min | Members tick the list; ask two of them to explain one item each. |

Core total, recaps quick: 3 h 35 min, not counting breaks and questions.

## Before the session

Members build once at home: `git pull`, `docker build -t dit-course docker/`, then in the container `cd /code && colcon build` (about 15 s) and `cd /code/c && make`.
Start the container with `--cap-add SYS_NICE`: `chrt` and negative nice values need it. As root in
the container (the default), `chrt` works; as another user it doesn't.

## Notes

- Wrong totals, PIDs, thread IDs and addresses differ every run; say so once.
- If someone's `counter_parallel` prints 200000, run it again: the two scans have to overlap in time.
  In our runs it was wrong 11 of 11 times (114018 to 171051).
- The callback-group pitfall (a group in a local variable never fires) was found while writing the
  examples; it is a good story to tell. The same weak-reference trap applies to a node handed to an
  executor as a temporary: keep it in a variable.
- Docker hides `/proc/interrupts` in containers (the file is empty). Show it on the laptop itself.
- `pkill -f 'while :'` also matches a `bash -c '... while :...'` wrapper if you script the demo;
  the worksheet's `pkill -f '^sh -c while'` doesn't.
- `ask_blocking` ignores Ctrl+C on purpose (the thread never returns from the callback). Have a
  second terminal ready for `kill -KILL`.
- The walkthrough is in both languages: press L to switch.

## If time runs short

- Teach both recaps as quick passes (saves about 20 min).
- In Part 3, show the `late` table instead of running all four (saves 10 min).
- In Part 4, show the `own_loop` runs from the page instead of live (saves 5 min).
- In Part 6, tell the RTOS box and skip `/proc/interrupts` (saves 5 min).
- Keep Walkthrough 1 and the live deadlock: they are the two moments the session is built for.
