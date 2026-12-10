// add_client.cpp: a service client that never blocks. Reference for the OS-2 recap
// "Services and clients", and the fix for the deadlock in Part 5.
//
// Every second, a timer asks /add_two_ints for 1 + 2, without waiting: it hands ROS a
// response callback, which the executor calls when the reply arrives.
//   T1: ros2 run os2_demo add_server
//   T2: ros2 run os2_demo add_client
#include <chrono>
#include <memory>
#include <example_interfaces/srv/add_two_ints.hpp>
#include <rclcpp/rclcpp.hpp>

using namespace std::chrono_literals;
using AddTwoInts = example_interfaces::srv::AddTwoInts;

class AddClient : public rclcpp::Node {
public:
  AddClient() : Node("add_client") {
    client_ = create_client<AddTwoInts>("add_two_ints");  // a client for that service
    timer_ = create_wall_timer(1s, [this] { on_timer(); });
  }

private:
  void on_timer() {
    if (!client_->service_is_ready()) {  // is a server there? (never wait for it here)
      RCLCPP_INFO(get_logger(), "no server yet");
      return;
    }
    auto req = std::make_shared<AddTwoInts::Request>();
    req->a = 1;
    req->b = 2;
    RCLCPP_INFO(get_logger(), "asking %ld + %ld", req->a, req->b);
    // Send, and return at once. The executor calls the lambda when the reply arrives.
    client_->async_send_request(req, [this](rclcpp::Client<AddTwoInts>::SharedFuture f) {
      RCLCPP_INFO(get_logger(), "got %ld", f.get()->sum);  // the reply is here: get() won't wait
    });
  }

  rclcpp::Client<AddTwoInts>::SharedPtr client_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char ** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<AddClient>());
  rclcpp::shutdown();
  return 0;
}
