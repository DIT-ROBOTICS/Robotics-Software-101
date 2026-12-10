# 第 1 章：第一個 node

目標：寫一個每秒印一次 `hello N` 的 node。

| 檔案 | 你要做的 |
|---|---|
| `hello_cpp/src/hello.cpp` | `TODO 1`：建立 timer。`TODO 2`：在 callback 裡計數並印出 |
| `hello_py/hello_py/hello.py` | 同上，Python 版 |

`CMakeLists.txt`、`package.xml`、`setup.py` 已經寫好，這章不用動，第 2 章再解釋。

## 編譯、執行

```bash
cd ~/tutorial_ws
colcon build --symlink-install --packages-select hello_cpp hello_py
source install/setup.bash
ros2 run hello_cpp hello
```

寫完 `TODO` 應該看到下面這樣（按 Ctrl+C 停止；每行其實還有一個時間戳記，這裡省略）：

```
[INFO] [hello]: node started
[INFO] [hello]: hello 1
[INFO] [hello]: hello 2
[INFO] [hello]: hello 3
```

`[hello]` 是 node 的名字。Python 版用 `ros2 run hello_py hello`，輸出一樣。

## 試試看

1. node 執行時，開另一個 terminal（記得先 `source install/setup.bash`），輸入 `ros2 node list`，會看到 `/hello`。
2. 把 `main` 裡 `rclcpp::spin(node);` 那行註解掉，重新 build 再執行。會發生什麼事？為什麼？

<details>
<summary>第 2 題的答案</summary>

只印出 `node started`，程式就立刻結束了，`hello 1` 一行都沒有。timer 雖然建好了，但沒有 spin，就沒有人在「等時間到」，callback 永遠不會被呼叫，`main` 就直接往下執行到結束。

</details>
