# DIT Robotics · 軟體加深加廣

這是軟體加深加廣系列課程的程式碼。課程頁面在網站上：
https://dit-robotics.github.io/Robotics-Software-101/

English: see [README.md](README.md).

## 設定（只要做一次）

你需要 Docker 和網路。請在家裡做：建置時會下載大約 1 GB。

```sh
git clone --single-branch https://github.com/DIT-ROBOTICS/Robotics-Software-101.git
cd Robotics-Software-101
docker build -t dit-course docker/
```

## 每堂課之前

執行 `git pull` 拿到新的程式碼。如果 `docker/Dockerfile` 有改，就再執行一次 `docker build` 那一行。

## 這個 repo 裡有什麼

| 資料夾 | 內容 |
|---|---|
| `docker/` | 每堂課都用的容器 |
| `os-1/code/` | 第 1 堂：檔案與 process |
| `os-2/code/` | 第 2 堂：記憶體、並行與裝置 |
| `networking/code/` | 第 3 堂：網路與虛擬化 |
| `state-estimation/code/` | 第 4 堂：狀態估測 |
| `decision-making/code/` | 第 5 堂：決策、規劃與控制 |
| `ml/code/` | 第 6 堂：機器學習 |
| `landscape/code/` | 第 7 堂：機器人軟體全貌 |

每堂課的頁面一開始都會給你開啟這堂課容器的那一行指令。
