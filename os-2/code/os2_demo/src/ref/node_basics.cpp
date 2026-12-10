// node_basics.cpp: the parts of a ROS 2 node in C++, in one small program.
// Reference for the OS-2 recap "ROS 2 C++ you will read today".
//
// One node that publishes a number on /tick every 0.5 s and also subscribes to /tick,
// so it hears itself. Run it:   ros2 run os2_demo node_basics     (stop with Ctrl+C)
#include <memory>
#include <rclcpp/rclcpp.hpp>       // the ROS 2 C++ client library
#include <std_msgs/msg/int32.hpp>  // the message type we send: one int32 called "data"

using namespace std::chrono_literals;  // lets us write 500ms

// A node is a class that inherits from rclcpp::Node.
class Ticker : public rclcpp::Node {
public:
  Ticker() : Node("ticker") {  // "ticker" is the name ros2 node list shows
    // A publisher: sends Int32 messages on the topic /tick. 10 = how many to queue.
    pub_ = create_publisher<std_msgs::msg::Int32>("tick", 10);

    // A subscription: on_tick() is called for every message on /tick.
    sub_ = create_subscription<std_msgs::msg::Int32>(
        "tick", 10, [this](const std_msgs::msg::Int32 & msg) { on_tick(msg); });

    // A timer: on_timer() is called every 500 ms.
    timer_ = create_wall_timer(500ms, [this] { on_timer(); });
  }

private:
  // A callback: a function we hand to ROS, which calls it later, when something happens.
  void on_timer() {
    std_msgs::msg::Int32 msg;
    msg.data = ++n_;
    pub_->publish(msg);
    RCLCPP_INFO(get_logger(), "sent %d", msg.data);
  }

  void on_tick(const std_msgs::msg::Int32 & msg) {
    RCLCPP_INFO(get_logger(), "got  %d", msg.data);
  }

  int n_ = 0;
  // Keep every handle as a member. If a publisher, subscription or timer is destroyed
  // (for example, held only in a local variable), it silently stops working.
  rclcpp::Publisher<std_msgs::msg::Int32>::SharedPtr pub_;
  rclcpp::Subscription<std_msgs::msg::Int32>::SharedPtr sub_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char ** argv) {
  rclcpp::init(argc, argv);                    // start ROS 2 in this process
  rclcpp::spin(std::make_shared<Ticker>());    // run callbacks until Ctrl+C
  rclcpp::shutdown();                          // clean up
  return 0;
}
