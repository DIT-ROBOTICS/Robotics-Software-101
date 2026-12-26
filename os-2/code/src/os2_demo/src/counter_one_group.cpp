// counter_one_group.cpp: fix 1 for the puzzle (Part 4).
//
// counter_parallel.cpp, but front and rear share ONE mutually exclusive group (marked FIX).
// The executor still has many threads, yet the group lets only one scan run at a time,
// so count_++ is never run by two threads at once.
//
//   ros2 run os2_demo counter_one_group
#include <memory>
#include <rclcpp/rclcpp.hpp>

using namespace std::chrono_literals;

class PointCounter : public rclcpp::Node {
public:
  PointCounter() : Node("point_counter") {
    scans_group_ = create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive);  // FIX
    front_ = create_wall_timer(10ms, [this] { on_scan(front_); }, scans_group_);  // FIX: same group
    rear_ = create_wall_timer(10ms, [this] { on_scan(rear_); }, scans_group_);    // FIX: same group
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
  rclcpp::CallbackGroup::SharedPtr scans_group_;  // FIX
  rclcpp::TimerBase::SharedPtr front_, rear_, report_;
};

int main(int argc, char ** argv) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<PointCounter>();
  rclcpp::executors::MultiThreadedExecutor exec;
  exec.add_node(node);
  exec.spin();
  return 0;
}
