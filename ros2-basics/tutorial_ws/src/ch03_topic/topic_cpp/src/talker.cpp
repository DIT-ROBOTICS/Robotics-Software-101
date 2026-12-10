// 第 3 章：Topic，talker（發送端）
// 目標：每 0.5 秒在 topic "test_topic" 上送出一則 "hello N"。
//
//   topic    ：一個有名字的頻道。publisher 往裡面送 message，
//              每個訂閱（subscribe）同名 topic 的 node 都會收到。
//   message  ：topic 上傳的資料，型別是固定的。這裡用 std_msgs/msg/String，
//              它只有一個欄位 data（字串）。用 `ros2 interface show std_msgs/msg/String` 看。
//   publisher：node 用來送 message 的物件。
//
// node、timer、spin 的寫法和第 1 章一樣。

#include <chrono>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"  // message 型別的 header：std_msgs/msg/String → std_msgs/msg/string.hpp

using namespace std::chrono_literals;

class Talker : public rclcpp::Node
{
public:
  Talker()
  : Node("talker")
  {
    // TODO 1：建立 publisher，型別 std_msgs::msg::String，topic 名稱 "test_topic"，佇列長度 10。
    //   publisher_ = create_publisher<型別>("topic 名稱", 佇列長度);
    //   佇列長度：網路來不及送時，最多先存幾則，超過就丟掉最舊的。

    timer_ = create_wall_timer(500ms, [this]() { on_timer(); });  // 第 1 章的 timer
  }

private:
  void on_timer()
  {
    count_++;
    // TODO 2：建立一則 message，填好內容，再 publish 出去。
    //   std_msgs::msg::String msg;
    //   msg.data = "hello " + std::to_string(count_);
    //   publisher_->publish(msg);
    //   最後用 RCLCPP_INFO 印出送了什麼。std::string 要用 .c_str() 才能給 %s。
  }

  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr publisher_;
  rclcpp::TimerBase::SharedPtr timer_;
  int count_ = 0;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<Talker>());
  rclcpp::shutdown();
  return 0;
}
