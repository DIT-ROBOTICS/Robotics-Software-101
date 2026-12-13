// receiver_demo: why each receiver gets its own thread (Part 2).
//
// Another group's node publishes the rival's position 20 times a second. Our engine keeps it on
// the blackboard, and a one-node behavior tree reads it every tick. The match is a tick loop that
// holds the main thread: tick, sleep 100 ms, repeat. Three ways to keep the blackboard fresh:
//
//   ros2 run match_demo receiver_demo frozen     # subscription on the engine's node, never spun
//   ros2 run match_demo receiver_demo spin_some  # spin_some() once per tick, one thread
//   ros2 run match_demo receiver_demo thread     # a receiver with its own executor and thread
//   ros2 run match_demo receiver_demo spin_some 1  # the same, keeping only the newest message
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <thread>
#include <behaviortree_cpp/bt_factory.h>
#include <geometry_msgs/msg/point_stamped.hpp>
#include <rclcpp/rclcpp.hpp>

using namespace std::chrono_literals;
using geometry_msgs::msg::PointStamped;

static rclcpp::Clock wall(RCL_STEADY_TIME);
static double now_s() { return wall.now().seconds(); }

// Stands in for another group's node (in its own process on the robot): the rival's position,
// 20 times a second, stamped with the time it was measured.
class RivalTracker : public rclcpp::Node {
public:
  RivalTracker() : Node("rival_tracker") {
    pub_ = create_publisher<PointStamped>("rival", 10);
    timer_ = create_wall_timer(50ms, [this] {
      PointStamped m;
      m.header.stamp = wall.now();
      m.point.x = 2.60 - 0.01 * n_++;  // the rival drives slowly towards us
      pub_->publish(m);
    });
  }
private:
  rclcpp::Publisher<PointStamped>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  int n_ = 0;
};

// The tree's only leaf: read the rival from the blackboard, say how old it is once a second.
class LookAtRival : public BT::SyncActionNode {
public:
  LookAtRival(const std::string & n, const BT::NodeConfig & c, double * t0) : SyncActionNode(n, c), t0_(t0) {}
  static BT::PortsList providedPorts() { return {}; }
  BT::NodeStatus tick() override {
    if (++ticks_ % 10 == 0) {
      auto bb = config().blackboard;
      double x = bb->get<double>("rival_x");
      double stamp = bb->get<double>("rival_stamp");
      std::printf("[match %3.1f s] tree reads rival x = %.2f m, from a message %.2f s old\n",
                  now_s() - *t0_, x, now_s() - stamp);
      std::fflush(stdout);
    }
    return BT::NodeStatus::SUCCESS;
  }
private:
  double * t0_;
  int ticks_ = 0;
};

// The receiver: a subscription that writes into the blackboard. With a callback group of its
// own, it can be spun by its own executor, on its own thread, apart from the engine's node.
class RivalReceiver {
public:
  RivalReceiver(rclcpp::Node::SharedPtr node, BT::Blackboard::Ptr bb, bool own_thread, int depth) : bb_(bb) {
    rclcpp::SubscriptionOptions opts;
    if (own_thread) {
      group_ = node->create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive, false);
      opts.callback_group = group_;
    }
    sub_ = node->create_subscription<PointStamped>("rival", depth, [this](PointStamped::SharedPtr m) {
      bb_->set("rival_x", m->point.x);                                   // runs on whichever
      bb_->set("rival_stamp", rclcpp::Time(m->header.stamp).seconds());  // thread spins it
    }, opts);
    if (own_thread) {
      exec_.add_callback_group(group_, node->get_node_base_interface());
      thread_ = std::thread([this] { while (running_) exec_.spin_once(20ms); });
    }
  }
  ~RivalReceiver() { running_ = false; if (thread_.joinable()) thread_.join(); }
private:
  BT::Blackboard::Ptr bb_;
  rclcpp::CallbackGroup::SharedPtr group_;
  rclcpp::Subscription<PointStamped>::SharedPtr sub_;
  rclcpp::executors::SingleThreadedExecutor exec_;
  std::thread thread_;
  std::atomic<bool> running_{true};
};

int main(int argc, char ** argv) {
  rclcpp::init(argc, argv);
  const std::string mode = argc > 1 ? argv[1] : "frozen";
  const int depth = argc > 2 ? std::atoi(argv[2]) : 10;  // how many messages the queue keeps

  // the other group's node, spun on its own thread (on the robot: its own process)
  auto rival = std::make_shared<RivalTracker>();
  rclcpp::executors::SingleThreadedExecutor rival_exec;
  rival_exec.add_node(rival);
  std::thread rival_thread([&] { rival_exec.spin(); });

  // the engine: one node, one blackboard, one tree
  auto engine = std::make_shared<rclcpp::Node>("engine");
  double t0 = 0.0;
  BT::BehaviorTreeFactory factory;
  factory.registerNodeType<LookAtRival>("LookAtRival", &t0);
  auto tree = factory.createTreeFromText(
      R"(<root BTCPP_format="4"><BehaviorTree ID="T"><LookAtRival/></BehaviorTree></root>)");
  auto bb = tree.rootBlackboard();
  RivalReceiver receiver(engine, bb, mode == "thread", depth);

  // before the start: the engine's main thread spins its node, like a startup loop does
  std::printf("mode: %s, queue depth %d\n", mode.c_str(), depth);
  const double ready = now_s();
  while (now_s() - ready < 1.0) { rclcpp::spin_some(engine); std::this_thread::sleep_for(10ms); }
  std::printf("before the start: rival x = %.2f m\n", bb->get<double>("rival_x"));

  // the match: tick, sleep, repeat. This loop holds the main thread until the end.
  t0 = now_s();
  while (now_s() - t0 < 3.0 - 1e-3) {
    tree.tickOnce();
    if (mode == "spin_some") rclcpp::spin_some(engine);  // let waiting callbacks run, once per tick
    std::this_thread::sleep_for(100ms);
  }

  rival_exec.cancel();
  rival_thread.join();
  rclcpp::shutdown();
  return 0;
}
