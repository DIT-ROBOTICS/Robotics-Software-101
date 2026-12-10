// 第 3 章：Topic，listener（接收端）
// 目標：訂閱 "test_topic"，每收到一則 message 就印出 "I heard: ..."。
//
//   subscription：node 用來收 message 的物件。建立時給它一個 callback，
//                 每收到一則 message，spin 就會呼叫這個 callback，並把 message 傳進去。
//
// 這個 node 沒有 timer：它什麼時候做事，完全看 message 什麼時候到。
// spin 除了處理 timer，也負責處理「收到 message」這件事。

#include <memory>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class Listener : public rclcpp::Node
{
public:
  Listener()
  : Node("listener")
  {
    // TODO 1：建立 subscription，型別、topic 名稱都要和 talker 一樣，佇列長度 10。
    //   subscription_ = create_subscription<型別>("topic 名稱", 佇列長度, callback);
    //   callback 寫成 lambda，參數就是收到的 message：
    //     [this](const std_msgs::msg::String & msg) { on_message(msg); }
    //   topic 名稱打錯不會有任何錯誤訊息，只會什麼都收不到。
  }

private:
  void on_message(const std_msgs::msg::String & msg)
  {
    // TODO 2：用 RCLCPP_INFO 印出 "I heard: <msg.data 的內容>"。
    (void)msg;  // 寫完 TODO 2 後刪掉這行（它只是讓編譯器不要警告「msg 沒用到」）
  }

  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr subscription_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<Listener>());
  rclcpp::shutdown();
  return 0;
}
