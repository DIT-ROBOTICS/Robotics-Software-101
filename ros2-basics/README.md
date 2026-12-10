# ROS 2 basics: additions to the Notion tutorial

The club's ROS 2 tutorial lives on Notion (https://ditrobotics.notion.site/ROS2-228c8b048fcf80178d03c0f41c5a1a59).
This folder holds the sections we added to it and the code behind them.

| Path | What it is |
|---|---|
| `sections/A–H.md`, `J.md` | Section text (繁體中文) to paste into Notion; `unused/I.md` was not pasted |
| `code/` | Every example (Python and C++), tested on ROS 2 Humble |
| `build.py`, `template.html` | Build the paste page: `python3 build.py template.html OUT.html` |
| `verify/` | A Humble container with the examples set up as the tutorial says; see `verify/README.md` |
| `tutorial_ws/` | The students' workspace: one ready-made package per chapter, node files with `TODO`s that still compile. Ch 2 (package) is built by hand, so it only has a README |
| `tutorial_ws_solution/` | The same paths with the `TODO`s filled in, plus the ch 2 packages as `ros2 pkg create` makes them |
| `verify/check_tutorial_ws.sh` | `skeleton`: build `tutorial_ws` and start every node. `solution`: copy the solutions over it, build, run each chapter. Uses the `dit-course` image |

Change the code here first, run it in `verify/`, then update Notion.
