// counter_mutex.cpp: fix 2 for the puzzle (Part 5).
//
// counter_parallel.cpp (two groups, many threads), plus a mutex that every count_++ must
// hold (marked FIX). The scans still run at the same time; the mutex makes them take turns
// only for the one line that touches count_.
//
//   ros2 run os2_demo counter_mutex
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
    for (int i = 0; i < 100000; ++i) {
      std::lock_guard<std::mutex> lock(count_mutex_);  // FIX: lock here, unlock at the }
      count_++;
    }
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
