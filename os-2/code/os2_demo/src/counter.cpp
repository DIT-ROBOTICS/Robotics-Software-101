// counter.cpp: the OS-2 running example, as first written.
//
// Two callbacks, front and rear, each go through one scan of 100000 points and count every
// point into the same member, count_. A third callback reports the total after 1 s.
// One thread runs all three, one at a time.
//
//   ros2 run os2_demo counter
#include <memory>
#include <rclcpp/rclcpp.hpp>

using namespace std::chrono_literals;

class PointCounter : public rclcpp::Node {
public:
  PointCounter() : Node("point_counter") {
    front_ = create_wall_timer(10ms, [this] { on_scan(front_); });
    rear_ = create_wall_timer(10ms, [this] { on_scan(rear_); });
    report_ = create_wall_timer(1s, [this] { on_report(); });
  }

private:
  void on_scan(rclcpp::TimerBase::SharedPtr & timer) {
    timer->cancel();  // one scan from each side is enough for this demo
    for (int i = 0; i < 100000; ++i) {
      count_++;
    }
  }

  void on_report() {
    RCLCPP_INFO(get_logger(), "expected 200000, got %d", count_);
    rclcpp::shutdown();
  }

  int count_ = 0;
  rclcpp::TimerBase::SharedPtr front_, rear_, report_;
};

int main(int argc, char ** argv) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<PointCounter>();
  rclcpp::executors::SingleThreadedExecutor exec;
  exec.add_node(node);
  exec.spin();
  return 0;
}
