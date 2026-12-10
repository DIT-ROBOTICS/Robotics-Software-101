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
    subscription_ = create_subscription<std_msgs::msg::String>(
      "test_topic", 10,
      [this](const std_msgs::msg::String & msg) { on_message(msg); });
  }

private:
  void on_message(const std_msgs::msg::String & msg)
  {
    RCLCPP_INFO(get_logger(), "I heard: %s", msg.data.c_str());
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
