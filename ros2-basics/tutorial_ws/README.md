# tutorial_ws：ROS 2 教學的練習 workspace

這是 Notion ROS 2 教學（https://ditrobotics.notion.site/ROS2-228c8b048fcf80178d03c0f41c5a1a59 ）配套的 workspace。
每一章的 package 都已經建好、可以編譯，你只要打開檔案，照著 `TODO` 把程式寫完。

教學文字在 Notion；這裡放的是程式。每個 `TODO` 上面的註解會講你需要的觀念，所以兩邊對照著看最容易。

## 開始

需要 ROS 2 Humble（照 Notion 的安裝章節裝好）。把這個資料夾放在 `~/tutorial_ws`，然後：

```bash
cd ~/tutorial_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

還沒寫任何 `TODO` 也能編譯成功：每個 node 都能執行，只是還不會做事。

## 章節

| 章 | 資料夾 | 學什麼 | 你要做的 |
|---|---|---|---|
| 1 | `src/ch01_node/` | node、logger、timer、spin | 填 `hello.cpp`（和 `hello.py`）的 `TODO` |
| 2 | `src/ch02_package/` | package、CMakeLists.txt、setup.py、colcon | 從零自己建一個 package（這章沒有現成的） |
| 3 | `src/ch03_topic/` | topic、message、publisher、subscription | 填 `talker`、`listener` 的 `TODO` |

先寫 C++，再寫 Python。兩種語言的觀念完全一樣，檔案和 `TODO` 也是一一對應的。

## 每一章的流程

1. 打開該章的 `README.md`，看要做什麼、跑起來應該看到什麼。
2. 填 `TODO`。
3. 編譯該章的 package，再執行：
   ```bash
   cd ~/tutorial_ws
   colcon build --symlink-install --packages-select topic_cpp
   source install/setup.bash
   ros2 run topic_cpp talker
   ```
   - C++ 每次改完都要重新 build。
   - Python 因為用了 `--symlink-install`，改完存檔直接重跑就好（新增檔案或改 `setup.py` 時才要重新 build）。
   - 每開一個新的 terminal，都要先 `source install/setup.bash`。

## 解答

在 `tutorial_ws_solution/`，路徑和這裡一一對應。先自己寫，卡住再看。
