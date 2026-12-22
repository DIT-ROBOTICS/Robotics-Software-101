# DIT Robotics · Robotics Software 101

This is the code for the Robotics Software 101 courses. The course pages are on the website:
https://dit-robotics.github.io/Robotics-Software-101/

中文說明請看 [README.zh-TW.md](README.zh-TW.md)。

## Setup (do this once)

You need Docker and an internet connection. Do this at home: the build downloads about 1 GB.

```sh
git clone --single-branch https://github.com/DIT-ROBOTICS/Robotics-Software-101.git
cd Robotics-Software-101
docker build -t dit-course docker/
```

## Before each course

Run `git pull` to get the new code. If `docker/Dockerfile` changed, run the `docker build` line
again.

## What is in this repo

| Folder | What it is |
|---|---|
| `docker/` | The container every course uses |
| `os-1/code/` | Course 01: Files and Processes |
| `os-2/code/` | Course 02: Memory, Concurrency and Devices |
| `networking/code/` | Course 03: Networking and Virtualization |
| `state-estimation/code/` | Course 04: State Estimation |
| `decision-making/code/` | Course 05: Decision-Making, Planning and Control |
| `ml/code/` | Course 06: Machine Learning |
| `landscape/code/` | Course 07: Robot Software Landscape |

Each course page starts with the command that opens the container for that course.
