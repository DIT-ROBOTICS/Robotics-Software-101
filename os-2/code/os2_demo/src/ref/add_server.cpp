// add_server.cpp: a service server. Reference for the OS-2 recap "Services and clients".
//
// Offers the service /add_two_ints: a request carries two numbers a and b, the reply
// carries their sum. Run it in its own terminal:   ros2 run os2_demo add_server
#include <memory>
#include <example_interfaces/srv/add_two_ints.hpp>
#include <rclcpp/rclcpp.hpp>

using AddTwoInts = example_interfaces::srv::AddTwoInts;

class AddServer : public rclcpp::Node {
public:
  AddServer() : Node("add_server") {
    // A service: ROS calls on_request() for every request that arrives on /add_two_ints.
    srv_ = create_service<AddTwoInts>(
        "add_two_ints",
        [this](const std::shared_ptr<AddTwoInts::Request> req,
               std::shared_ptr<AddTwoInts::Response> res) { on_request(*req, *res); });
  }

private:
  void on_request(const AddTwoInts::Request & req, AddTwoInts::Response & res) {
    res.sum = req.a + req.b;  // fill in the reply; ROS sends it back when we return
    RCLCPP_INFO(get_logger(), "%ld + %ld = %ld", req.a, req.b, res.sum);
  }

  rclcpp::Service<AddTwoInts>::SharedPtr srv_;
};

int main(int argc, char ** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<AddServer>());
  rclcpp::shutdown();
  return 0;
}
