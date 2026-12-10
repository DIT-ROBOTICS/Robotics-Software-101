# DIT Robotics · Robotics Software 101 (軟體加深加廣)

The code for the course series. The worksheets are on the course website:
https://dit-robotics.github.io/Robotics-Software-101/

課程系列的程式碼。學習單在課程網站上（連結如上）。

## Set up once / 設定一次

You need Docker and network. Build the image at home: it downloads ROS 2 (about 1 GB).
需要 Docker 和網路。請在家裡建置：會下載 ROS 2（大約 1 GB）。

```sh
git clone --single-branch https://github.com/DIT-ROBOTICS/Robotics-Software-101.git
cd Robotics-Software-101
docker build -t dit-course docker/
```

Before each course / 每堂課之前：`git pull`, and build again if `docker/Dockerfile` changed.
如果 `docker/Dockerfile` 有改，就再建置一次。

## What is here / 內容

| Folder | Course |
|---|---|
| `docker/` | the `dit-course` image every course uses / 每堂課共用的 image |
| `os-1/code/` | 01 · OS‑1: Files and Processes |
| `os-2/code/` | 02 · OS‑2: Memory, Concurrency and Devices |
| `networking/code/` | 03 · Networking & Virtualization |
| `state-estimation/code/` | 04 · State Estimation |

Each worksheet starts with the one command that opens the container for that course.
每份學習單一開始都會給你開啟這堂課容器的那一行指令。
