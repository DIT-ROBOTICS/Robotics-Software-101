# 第 2 章：自己建一個 package

第 1 章的 package 是我們先幫你建好的。這一章你從零自己建一個，把第 1 章寫好的 `hello` 搬進去。
做過一次，你就看得懂之後每一章的 `CMakeLists.txt`、`package.xml` 和 `setup.py` 在做什麼。

## 先認識名詞

- **package**：ROS 2 程式的最小發布單位，一個資料夾，裡面有：
  - 程式碼
  - `package.xml`：package 的名字、依賴哪些其他 package
  - `CMakeLists.txt`（C++）或 `setup.py`（Python）：怎麼編譯、裝到哪裡
- **workspace**：放很多 package 的資料夾。原始碼都放在 `src/` 底下。
- **colcon build**：編譯 workspace 裡的 package，產生三個資料夾：`build/`（編譯的中間檔）、`install/`（編好的程式）、`log/`。
- **source install/setup.bash**：告訴這個 terminal「`install/` 裡有哪些 package」。沒做的話，`ros2 run` 找不到你的 package。

## C++

### 1. 建立 package

```bash
cd ~/tutorial_ws/src/ch02_package
ros2 pkg create --build-type ament_cmake my_hello_cpp --dependencies rclcpp
```

- `--build-type ament_cmake`：C++ package
- `--dependencies rclcpp`：這個 package 會用到 `rclcpp`，它會自動幫你寫進 `package.xml` 和 `CMakeLists.txt`

### 2. 放進程式

把第 1 章寫好的 `hello.cpp` 複製進來：

```bash
cp ../ch01_node/hello_cpp/src/hello.cpp my_hello_cpp/src/
```

### 3. 在 CMakeLists.txt 加三行

打開 `my_hello_cpp/CMakeLists.txt`，在最後的 `ament_package()` **前面**加上：

```cmake
add_executable(hello src/hello.cpp)
ament_target_dependencies(hello rclcpp)
install(TARGETS hello DESTINATION lib/${PROJECT_NAME})
```

| 這一行 | 意思 |
|---|---|
| `add_executable(hello src/hello.cpp)` | 把 `src/hello.cpp` 編譯成一個叫 `hello` 的執行檔 |
| `ament_target_dependencies(hello rclcpp)` | `hello` 要用到 `rclcpp`，編譯時去找它的 header 和 library |
| `install(TARGETS hello DESTINATION lib/${PROJECT_NAME})` | 把 `hello` 裝到 `install/` 裡，`ros2 run` 才找得到 |

檔案裡其他自動產生的部分不用動：

- `add_compile_options(-Wall -Wextra -Wpedantic)`：讓編譯器多報一些警告
- `find_package(rclcpp REQUIRED)`：找到 `rclcpp` 這個 package
- `if(BUILD_TESTING) ... endif()`：自動檢查程式風格，這份教學用不到

### 4. 編譯、執行

```bash
cd ~/tutorial_ws
colcon build --symlink-install --packages-select my_hello_cpp
source install/setup.bash
ros2 run my_hello_cpp hello
```

輸出應該和第 1 章一樣。

## Python

### 1. 建立 package

```bash
cd ~/tutorial_ws/src/ch02_package
ros2 pkg create --build-type ament_python my_hello_py --dependencies rclpy
```

### 2. 放進程式

Python 程式放在和 package 同名的子資料夾裡：

```bash
cp ../ch01_node/hello_py/hello_py/hello.py my_hello_py/my_hello_py/
```

### 3. 在 setup.py 加一行

打開 `my_hello_py/setup.py`，在 `console_scripts` 裡加一行：

```python
    entry_points={
        'console_scripts': [
            'hello = my_hello_py.hello:main',
        ],
    },
```

意思是：建立一個叫 `hello` 的執行檔，執行時呼叫 `my_hello_py/hello.py` 裡的 `main()`。

### 4. 編譯、執行

```bash
cd ~/tutorial_ws
colcon build --symlink-install --packages-select my_hello_py
source install/setup.bash
ros2 run my_hello_py hello
```

## 對照一下

打開 `ch01_node/hello_cpp/CMakeLists.txt` 和 `ch03_topic/topic_cpp/CMakeLists.txt`，你會看到一樣的三行，只是每個 node 各一組。
之後每一章都是這樣：package 我們先建好，你專心寫 node。想自己多加一個 node 時，就照這一章加上那三行（或 `setup.py` 的那一行）。

## 常見錯誤

下面的錯誤訊息都是實際做錯一步時看到的：

| 你看到 | 原因 | 怎麼修 |
|---|---|---|
| `Package 'my_hello_cpp' not found` | 這個 terminal 沒有 `source install/setup.bash`（每開一個新 terminal 都要） | `source install/setup.bash` |
| `No executable found` | 少了 `add_executable` 或 `install`（Python：少了 `console_scripts` 那行），或改完沒重新 build | 補上，重新 `colcon build` |
| `fatal error: rclcpp/rclcpp.hpp: No such file or directory` | 少了 `ament_target_dependencies(hello rclcpp)` | 補上，重新 `colcon build` |
