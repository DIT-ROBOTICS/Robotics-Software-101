// 第 1 章：第一個 node
// 目標：寫一個每秒印一次 "hello 1"、"hello 2"……的 node。
//
// 先認識三個名詞：
//   node  ：ROS 2 程式的基本單位。每個 node 都有名字，跑起來後用 `ros2 node list` 看得到。
//   timer ：每隔固定時間，呼叫一次你指定的函式。這種「事情發生時才被呼叫」的函式叫 callback。
//   spin  ：讓 node 開始等事情發生（時間到、收到訊息……），發生了就呼叫對應的 callback。
//           沒有 spin，callback 永遠不會被呼叫。

#include <chrono>
#include <memory>

#include "rclcpp/rclcpp.hpp"

using namespace std::chrono_literals;  // 這樣才能寫 1s、500ms 這種時間

// 自己的 node 就是一個繼承 rclcpp::Node 的 class
class Hello : public rclcpp::Node
{
public:
  Hello()
  : Node("hello")  // node 的名字，ros2 node list 會看到 /hello
  {
    // get_logger() 拿到這個 node 的 logger；RCLCPP_INFO 的用法跟 printf 一樣
    RCLCPP_INFO(get_logger(), "node started");

    // TODO 1：建立一個每 1 秒觸發一次的 timer，時間到就呼叫 on_timer()。
    //   timer_ = create_wall_timer(週期, callback);
    //   - 週期寫 1s
    //   - callback 寫成 lambda：[this]() { on_timer(); }
    //   - 一定要存進 timer_：timer 物件不見了，timer 就停了
  }

private:
  // timer 每觸發一次，就會呼叫這個函式
  void on_timer()
  {
    // TODO 2：count_ 加 1，然後用 RCLCPP_INFO 印出 "hello N"（N 是 count_）。
    //   整數的格式是 %d，和 printf 一樣
  }

  rclcpp::TimerBase::SharedPtr timer_;
  int count_ = 0;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);               // 1. 初始化 ROS 2，每個 node 程式都要先做
  auto node = std::make_shared<Hello>();  // 2. 建立 node（會執行上面的 constructor）
  rclcpp::spin(node);                     // 3. 開始等事情發生、呼叫 callback，直到按 Ctrl+C
  rclcpp::shutdown();                     // 4. 收尾
  return 0;
}
