// executors.cpp: what runs your callbacks, and which callbacks may run at the same time.
// Reference for the OS-2 recap "Executors and callback groups".
//
// Two timers in one node:
//   slow: every 1 s, works for 0.8 s (here: sleeps, to stand in for real work)
//   fast: every 0.2 s, takes almost no time
// Each line shows the time since start and the thread that ran the callback.
//
//   ros2 run os2_demo executors single      one thread: fast waits whenever slow runs
//   ros2 run os2_demo executors multi       more threads, default group: fast still waits
//   ros2 run os2_demo executors groups      more threads, one group each: fast never waits
#include <chrono>
#include <cstdio>
#include <cstring>
#include <memory>
#include <string>
#include <thread>
#include <unistd.h>  // gettid(): this thread's ID, as the kernel numbers it
#include <rclcpp/rclcpp.hpp>

using namespace std::chrono_literals;

class Demo : public rclcpp::Node {
public:
  explicit Demo(bool own_groups) : Node("executors_demo") {
    if (own_groups) {
      // A callback group is a set of callbacks with one rule. MutuallyExclusive: at most
      // one callback of the group runs at a time. (Reentrant: any number at a time.)
      // Keep groups as members: the node only remembers them weakly, so a group held in a
      // local variable is deleted when the constructor returns, and its timers never fire.
      slow_group_ = create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive);
      fast_group_ = create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive);
    }
    // The third argument puts the timer in a group. nullptr (the default) means the node's
    // default group, which is MutuallyExclusive: callbacks in it never overlap.
    slow_ = create_wall_timer(1s, [this] { slow(); }, slow_group_);
    fast_ = create_wall_timer(200ms, [this] { fast(); }, fast_group_);
  }

private:
  void slow() {
    log("slow starts");
    std::this_thread::sleep_for(800ms);
    log("slow ends");
  }
  void fast() { log("fast"); }

  void log(const char * what) {
    double t = std::chrono::duration<double>(std::chrono::steady_clock::now() - start_).count();
    std::printf("%5.2f s  %-12s thread %d\n", t, what, (int)gettid());
  }

  std::chrono::steady_clock::time_point start_ = std::chrono::steady_clock::now();
  rclcpp::CallbackGroup::SharedPtr slow_group_, fast_group_;  // nullptr unless own_groups
  rclcpp::TimerBase::SharedPtr slow_, fast_;
};

int main(int argc, char ** argv) {
  std::setvbuf(stdout, nullptr, _IOLBF, 0);  // print each line at once, even into a pipe
  rclcpp::init(argc, argv);
  std::string mode = argc > 1 ? argv[1] : "single";
  auto node = std::make_shared<Demo>(mode == "groups");

  if (mode == "single") {
    // What rclcpp::spin(node) does for you: one thread runs every callback, one at a time.
    rclcpp::executors::SingleThreadedExecutor exec;
    exec.add_node(node);
    exec.spin();
  } else {
    // A pool of threads (one per CPU by default). A free thread takes the next ready
    // callback, but only if that callback's group allows it to run now.
    rclcpp::executors::MultiThreadedExecutor exec;
    exec.add_node(node);
    exec.spin();
  }
  rclcpp::shutdown();
  return 0;
}
