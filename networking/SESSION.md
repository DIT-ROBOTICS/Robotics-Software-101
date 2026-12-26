# Session plan: Course 03, Networking & Virtualization ("Where Did My Message Go?")

For the presenter. Members never see this file: the worksheet shows no times. (The repo is public,
so anyone can still read it on GitHub. Keep it to timing and teaching notes.)

The session is about 4 hours. The core below is about 3 h, which leaves room for breaks
and questions. Have both containers ready before the session starts (see "Before the session").

| Part | Time | What happens |
|---|---|---|
| 1 · The topic is there. The messages aren't. | 20 min | Start with what a container is: the flat in an apartment building, then `hostname` and `ps -e` inside one (only `bash` as PID 1). Say in one sentence what `--net host` does. Then the puzzle, live with `--net host`: talker in T1, listener in T2 (silent), then `ros2 topic list`, `topic info`, `node list` in T3. Then restart without `--net host` and it works. Everyone writes down a guess. Don't explain anything yet. |
| 2 · Four layers | 50 min | Letter-in-envelopes story, then the four-layer table (keep it on screen; every h3 after it is one row). Link: `ip addr`, point at `link/ether` and `mtu 1500`. Network: `ip route` (read it bottom up), `ping`, then `ip neigh` as the place the two layers meet. Transport: ports with the building/flat picture, `ss -ulpn` on the talker, then the TCP/UDP table (one minute). Application: "the language two programs agree on", the club-room story, the three casts (one minute), then read the `tcpdump` lines against the discovery figure. Stress the highlighted sentence: seeing a topic proves only discovery. End on the packet figure: ask the room which layer reads each box before showing the chips, then the tool table. Competition-day box: tell it, don't run anything. |
| 3 · QoS | 25 min | Run the best-effort talker live and read the warning. Ask the room to fill in the compatibility table before showing it. Late joiner with `map_pub.py`. Quiz cards, especially the `ros2 topic echo` one. |
| 4 · VMs and containers | 20 min | House vs flat. `uname -r` in both. The figure. Namespaces table, then the `readlink` table: ask the room what `--net host` shares before revealing the highlighted line. |
| 5 · Docker networks, and the answer | 35 min | Bridge and NAT (tell `-p`, don't run it). Why robots use the host network. Then the answer: the note in the pigeonhole, the GIDs, the two `/dev/shm` listings, the fix. Walkthrough 1 on the projector (about 12 min): stop at step 7 and ask the room what happens to `hello 4`. Go back to the guesses from Part 1. |
| Try it | 10 min | Reproduce, read the GIDs and `/dev/shm`, fix with `--ipc host`. |
| Take home | 5 min | Members tick the list; ask two of them to explain one item each. |

Core total: about 2 h 45, not counting breaks and questions.

## Presenting

Show the worksheet itself on the projector and scroll it; members follow on their own laptops.
K toggles a laser pointer, on the worksheet and in the walkthrough.

## Before the session

This course added network tools to the image, so everyone must `git pull` and run
`docker build -t dit-course docker/` again (small: only the tools layer is new). Check, from the
top of the repo:

```bash
cd networking/code
docker run -it --rm --name robot -v "$PWD":/code dit-course bash
which ip ss ping tcpdump iptables fastdds
```

## Notes

- Addresses, PIDs, random ports and GIDs on the page come from our runs; yours will differ, but
  `172.17.0.2` / `.3` usually match if the robot container is started first. Say so once.
- With `--ipc host`, Fast DDS's files go into the laptop's own `/dev/shm`. Stopping nodes with
  Ctrl+C removes them; `kill -9` leaves them behind (harmless, but they pile up).
- On Docker Desktop (Mac, Windows) the containers run in a small VM: addresses differ, and the
  `uname -r` comparison shows the VM's kernel, not the Mac's. Pair those members with a Linux user
  for the puzzle.
- If time runs short: tell `ip neigh` and the three casts instead of showing them, and skip the
  `tcpdump` listing (read the discovery figure only). Keep the four-layer table, the packet figure,
  the discovery figure and walkthrough 1.
- Image layers, the `-p 8000:8000` web-server demo, the `iptables` multicast-drop demo and the Fast
  DDS discovery server are in Go deeper. Mention them only if someone asks why the rebuild was small, how to reach a container
  from outside, or how to get ROS 2 working on a Wi‑Fi that blocks multicast.
- The walkthrough is in both languages: press L to switch.
- `ros2 node list` in the puzzle: through the ROS 2 daemon it misses the talker, but in a re-run
  `ros2 node list --no-daemon` listed both nodes while the listener still got nothing. If a member
  sees the talker in the node list, the puzzle still holds: the listener is silent.
