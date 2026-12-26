// counter_local.cpp: fix 2, faster (Part 5).
//
// Like counter_mutex.cpp, but each scan counts into its own local variable, which no other
// thread can see, and adds that to count_ once, under the lock (marked FIX).
//
//   ros2 run os2_demo counter_local
#include <memory>
#include <mutex>
#include <rclcpp/rclcpp.hpp>

using namespace std::chrono_literals;

class PointCounter : public rclcpp::Node {
public:
  PointCounter() : Node("point_counter") {
    front_group_ = create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive);
    rear_group_ = create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive);
    front_ = create_wall_timer(10ms, [this] { on_scan(front_); }, front_group_);
    rear_ = create_wall_timer(10ms, [this] { on_scan(rear_); }, rear_group_);
    report_ = create_wall_timer(1s, [this] { on_report(); });
  }

private:
  void on_scan(rclcpp::TimerBase::SharedPtr & timer) {
    timer->cancel();  // one scan from each side is enough for this demo
    int mine = 0;                                    // FIX: only this callback sees it
    for (int i = 0; i < 100000; ++i) {
      mine++;
    }
    std::lock_guard<std::mutex> lock(count_mutex_);  // FIX: lock once per scan
    count_ += mine;
  }

  void on_report() {
    std::lock_guard<std::mutex> lock(count_mutex_);  // FIX: reading count_ takes the lock too
    RCLCPP_INFO(get_logger(), "expected 200000, got %d", count_);
    rclcpp::shutdown();
  }

  int count_ = 0;
  std::mutex count_mutex_;  // FIX: guards count_
  rclcpp::CallbackGroup::SharedPtr front_group_, rear_group_;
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
