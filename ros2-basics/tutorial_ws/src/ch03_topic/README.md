# 第 3 章：Topic

目標：talker 每 0.5 秒在 topic `test_topic` 上送出 `hello N`，listener 收到後印出來。

| 檔案 | 你要做的 |
|---|---|
| `topic_cpp/src/talker.cpp` | `TODO 1`：建立 publisher。`TODO 2`：建立 message 並 publish |
| `topic_cpp/src/listener.cpp` | `TODO 1`：建立 subscription。`TODO 2`：在 callback 裡印出收到的內容 |
| `topic_py/topic_py/talker.py`、`listener.py` | 同上，Python 版 |

node、timer、spin 已經寫好了，寫法和第 1 章一樣。

## 編譯、執行

```bash
cd ~/tutorial_ws
colcon build --symlink-install --packages-select topic_cpp topic_py
source install/setup.bash
```

開兩個 terminal（都要 `source install/setup.bash`）：

| Terminal 1 | Terminal 2 |
|---|---|
| `ros2 run topic_cpp talker` | `ros2 run topic_cpp listener` |

Terminal 2 應該看到（省略時間戳記）：

```
[INFO] [listener]: I heard: hello 1
[INFO] [listener]: I heard: hello 2
[INFO] [listener]: I heard: hello 3
```

如果 talker 先跑了一陣子才開 listener，第一行就不是 `hello 1`：listener 只收得到它開始訂閱之後才送出的 message。

## 試試看

1. C++ 的 talker 配 Python 的 listener（`ros2 run topic_py listener`），收得到嗎？
   收得到：topic 只看名字和 message 型別，不管 node 是用什麼語言寫的。
2. talker 執行時，在第三個 terminal 輸入：
   - `ros2 topic list`：列出所有 topic，會看到 `/test_topic`
   - `ros2 topic echo /test_topic`：不用寫程式，直接看 topic 上的 message
   - `ros2 topic info /test_topic`：message 型別、有幾個 publisher 和 subscriber
3. 把 listener 的 topic 名稱改成 `test_topik`，重新 build 再執行。會看到錯誤訊息嗎？
   不會。程式正常執行，只是什麼都收不到。這時就用 `ros2 topic list` 檢查兩邊的名稱是不是一樣。
