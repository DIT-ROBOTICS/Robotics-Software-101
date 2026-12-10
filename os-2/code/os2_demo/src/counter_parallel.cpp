// counter_parallel.cpp: the OS-2 running example, "made faster".
//
// The same node as counter.cpp, with these changes (marked CHANGED): front and rear each get
// their own callback group, and a multi-threaded executor runs the node, so the two scans
// can be counted at the same time on two cores.
//
//   ros2 run os2_demo counter_parallel
#include <memory>
#include <rclcpp/rclcpp.hpp>

using namespace std::chrono_literals;

class PointCounter : public rclcpp::Node {
public:
  PointCounter() : Node("point_counter") {
    front_group_ = create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive);  // CHANGED
    rear_group_ = create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive);   // CHANGED
    front_ = create_wall_timer(10ms, [this] { on_scan(front_); }, front_group_);  // CHANGED
    rear_ = create_wall_timer(10ms, [this] { on_scan(rear_); }, rear_group_);    // CHANGED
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
  rclcpp::CallbackGroup::SharedPtr front_group_, rear_group_;  // CHANGED
  rclcpp::TimerBase::SharedPtr front_, rear_, report_;
};

int main(int argc, char ** argv) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<PointCounter>();
  rclcpp::executors::MultiThreadedExecutor exec;  // CHANGED
  exec.add_node(node);
  exec.spin();
  return 0;
}
