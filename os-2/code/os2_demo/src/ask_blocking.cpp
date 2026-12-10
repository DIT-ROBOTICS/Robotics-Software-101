// ask_blocking.cpp: the deadlock in Part 5.
//
// add_client.cpp written the "obvious" way: send the request, then wait for the reply
// inside the timer callback. On a single-threaded executor it freezes forever.
//   T1: ros2 run os2_demo add_server
//   T2: ros2 run os2_demo ask_blocking
#include <chrono>
#include <memory>
#include <example_interfaces/srv/add_two_ints.hpp>
#include <rclcpp/rclcpp.hpp>

using namespace std::chrono_literals;
using AddTwoInts = example_interfaces::srv::AddTwoInts;

class AskBlocking : public rclcpp::Node {
public:
  AskBlocking() : Node("ask_blocking") {
    client_ = create_client<AddTwoInts>("add_two_ints");
    timer_ = create_wall_timer(1s, [this] { on_timer(); });
  }

private:
  void on_timer() {
    if (!client_->service_is_ready()) {
      RCLCPP_INFO(get_logger(), "no server yet");
      return;
    }
    auto req = std::make_shared<AddTwoInts::Request>();
    req->a = 1;
    req->b = 2;
    RCLCPP_INFO(get_logger(), "asking %ld + %ld", req->a, req->b);
    auto future = client_->async_send_request(req);
    auto reply = future.get();  // BUG: waits for the reply, inside a callback
    RCLCPP_INFO(get_logger(), "got %ld", reply->sum);
  }

  rclcpp::Client<AddTwoInts>::SharedPtr client_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char ** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<AskBlocking>());
  rclcpp::shutdown();
  return 0;
}
