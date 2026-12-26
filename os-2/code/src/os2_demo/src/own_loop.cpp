// own_loop.cpp: a node with its own loop, and who runs its callbacks.
// Part 4, "Who turns the loop".
//
// The loop does its work every 0.2 s (here: sleeps, to stand in for real work) and prints the
// newest message it has seen. A second thread publishes the time every 20 ms, so a message
// says when it was sent.
//
//   ros2 run os2_demo own_loop none       never spins: the subscription callback never runs
//   ros2 run os2_demo own_loop some       spin_some() once per round: the data is fresh
//   ros2 run os2_demo own_loop deep       the same, with a queue of 10: the data is old
//   ros2 run os2_demo own_loop all        queue of 10, spin_all(): reads until nothing is left
#include <chrono>
#include <cstdio>
#include <memory>
#include <string>
#include <thread>
#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/float64.hpp>

using namespace std::chrono_literals;
using Float64 = std_msgs::msg::Float64;

static const auto start = std::chrono::steady_clock::now();
static double now() {
  return std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
}

int main(int argc, char ** argv) {
  std::setvbuf(stdout, nullptr, _IOLBF, 0);  // print each line at once, even into a pipe
  rclcpp::init(argc, argv);
  std::string mode = argc > 1 ? argv[1] : "none";
  auto node = std::make_shared<rclcpp::Node>("own_loop");

  // The callback only stores the message. It runs when, and on whichever thread, something
  // spins this node's executor.
  double newest = -1;  // send time of the newest message seen; -1: none yet
  size_t depth = (mode == "deep" || mode == "all") ? 10 : 1;  // how many unread messages ROS keeps for us
  auto sub = node->create_subscription<Float64>(
    "sent_at", depth, [&](Float64::SharedPtr m) { newest = m->data; });

  // The sender: a plain thread. Publishing doesn't need an executor; receiving does.
  auto pub = node->create_publisher<Float64>("sent_at", 10);
  std::thread sender([&] {
    while (rclcpp::ok()) {
      Float64 m;
      m.data = now();
      pub->publish(m);
      std::this_thread::sleep_for(20ms);
    }
  });

  rclcpp::executors::SingleThreadedExecutor exec;
  exec.add_node(node);

  // Our own loop, as a control loop or a behaviour-tree tick would have.
  for (int round = 0; round < 10; ++round) {
    if (mode == "all")
      exec.spin_all(10ms);   // keep running ready callbacks until none is left (at most 10 ms)
    else if (mode != "none")
      exec.spin_some();      // run the callbacks that are ready now, once each, then return
    if (newest < 0)
      std::printf("%5.2f s  newest message: none\n", now());
    else
      std::printf("%5.2f s  newest message: sent at %5.2f s (%3.0f ms old)\n",
                  now(), newest, (now() - newest) * 1000);
    std::this_thread::sleep_for(200ms);  // the loop's own work
  }

  rclcpp::shutdown();
  sender.join();
  return 0;
}
