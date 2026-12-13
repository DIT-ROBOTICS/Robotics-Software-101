// toy_match: one 100-second match of the toy robot, run by a behavior tree.
//
//   ros2 run match_demo toy_match                  # the tree in trees/match.xml
//   ros2 run match_demo toy_match match_clock.xml   # another tree in trees/ (or give a path)
//   ros2 run match_demo toy_match --speed 5         # watch it: 5x real time (default: instant)
//   ros2 run match_demo toy_match --no-rival        # the rival stays at home
//   ros2 run match_demo toy_match --status 0 7      # also print every node's status changes,
//                                                   # from 0 s to 7 s of the match
//
// The tree is read from the source folder each run, so you can edit the XML and run it again
// without rebuilding.
#include <chrono>
#include <cstring>
#include <memory>
#include <thread>
#include <behaviortree_cpp/loggers/abstract_logger.h>
#include "nodes.hpp"

// Prints every status change of every node, stamped with the match time.
class StatusPrinter : public BT::StatusChangeLogger {
public:
  StatusPrinter(const BT::Tree & tree, const World * w, double from, double to)
  : StatusChangeLogger(tree.rootNode()), w_(w), from_(from), to_(to) {}
  void callback(BT::Duration, const BT::TreeNode & node, NodeStatus prev, NodeStatus now) override {
    if (w_->t < from_ - 1e-9 || w_->t > to_ + 1e-9) return;
    std::printf("[%5.1f] status %-16s %s -> %s\n", w_->t, node.name().c_str(),
                BT::toStr(prev).c_str(), BT::toStr(now).c_str());
  }
  void flush() override {}
private:
  const World * w_;
  double from_, to_;
};

#ifndef TREE_DIR
#define TREE_DIR "trees"
#endif

int main(int argc, char ** argv) {
  std::string tree_file = std::string(TREE_DIR) + "/match.xml";
  double speed = 0.0;  // 0: as fast as possible
  bool rival = true;
  double status_from = -1, status_to = -1;
  for (int i = 1; i < argc; ++i) {
    if (!std::strcmp(argv[i], "--speed") && i + 1 < argc) speed = std::atof(argv[++i]);
    else if (!std::strcmp(argv[i], "--no-rival")) rival = false;
    else if (!std::strcmp(argv[i], "--status") && i + 2 < argc) {
      status_from = std::atof(argv[++i]); status_to = std::atof(argv[++i]);
    }
    else tree_file = std::strchr(argv[i], '/') ? argv[i] : std::string(TREE_DIR) + "/" + argv[i];
  }

  World world;
  world.rival_on = rival;
  BT::BehaviorTreeFactory factory;
  register_nodes(factory, &world);
  factory.registerBehaviorTreeFromFile(std::string(TREE_DIR) + "/tasks.xml");
  factory.registerBehaviorTreeFromFile(tree_file);
  BT::Tree tree = factory.createTree("Match");
  tree.rootBlackboard()->set("score", 0);
  tree.rootBlackboard()->set("match_time", 0.0);
  std::unique_ptr<StatusPrinter> printer;
  if (status_to >= 0) printer = std::make_unique<StatusPrinter>(tree, &world, status_from, status_to);

  const double dt = 0.1;  // the tree ticks 10 times per second of match time
  world.started = true;   // the start cord is pulled
  world.log("sim", "start: the match begins");
  NodeStatus status = NodeStatus::RUNNING;
  while (world.t < World::match_length - 1e-9) {
    if (status == NodeStatus::RUNNING) {
      tree.rootBlackboard()->set("match_time", world.t);  // the match clock, for the tree
      status = tree.tickOnce();
      if (status != NodeStatus::RUNNING) world.log("tree", "the tree has finished");
    }
    world.step(dt);
    if (speed > 0) std::this_thread::sleep_for(std::chrono::duration<double>(dt / speed));
  }
  world.log("sim", "time is up: the match is over");
  tree.haltTree();

  // The tree keeps its own count; the field knows which crates really are in our zone.
  std::printf("\nscore counted by the robot: %d\n", tree.rootBlackboard()->get<int>("score"));
  std::printf("crates really in our zone:  %d points\n", world.referee_score());
  return 0;
}
