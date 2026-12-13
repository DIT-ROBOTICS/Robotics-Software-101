// nodes.hpp: the behavior tree's leaves for the toy match. Each one talks to the World
// (world.hpp), which stands in for navigation, the firmware and the field.
#pragma once
#include <behaviortree_cpp/bt_factory.h>
#include "world.hpp"

using BT::NodeStatus;

// Decision: the next crate to fetch. Here: a fixed order, A, B, C, ... H. Fails when none is left.
class NextTask : public BT::SyncActionNode {
public:
  NextTask(const std::string & n, const BT::NodeConfig & c, World * w) : SyncActionNode(n, c), w_(w) {}
  static BT::PortsList providedPorts() { return {BT::OutputPort<std::string>("crate")}; }
  NodeStatus tick() override {
    if (next_ >= order_.size()) { w_->log("tree", "no task left"); return NodeStatus::FAILURE; }
    const std::string crate = order_[next_++];
    setOutput("crate", crate);
    w_->log("tree", "next task: crate " + crate);
    return NodeStatus::SUCCESS;
  }
private:
  World * w_;
  std::vector<std::string> order_{"A", "B", "C", "D", "E", "F", "G", "H"};
  size_t next_ = 0;
};

// Drive to a crate or to our zone. RUNNING until navigation says it has arrived.
class GoTo : public BT::StatefulActionNode {
public:
  GoTo(const std::string & n, const BT::NodeConfig & c, World * w) : StatefulActionNode(n, c), w_(w) {}
  static BT::PortsList providedPorts() { return {BT::InputPort<std::string>("goal")}; }
  NodeStatus onStart() override {
    goal_ = getInput<std::string>("goal").value();
    goal_id_ = w_->drive_to(goal_ == "zone" ? w_->zone : w_->crates.at(goal_).at);
    return NodeStatus::RUNNING;
  }
  NodeStatus onRunning() override {
    if (!w_->arrived()) return NodeStatus::RUNNING;
    w_->log("nav", "arrived at " + goal_);
    return NodeStatus::SUCCESS;
  }
  void onHalted() override {  // the tree no longer wants this goal: cancel it
    w_->cancel_goal(goal_id_);
    w_->log("nav", "goal " + goal_ + " cancelled");
  }
private:
  World * w_;
  std::string goal_;
  int goal_id_ = 0;
};

// Send a command to the firmware's gripper: "close" or "open". Returns at once.
class Gripper : public BT::SyncActionNode {
public:
  Gripper(const std::string & n, const BT::NodeConfig & c, World * w) : SyncActionNode(n, c), w_(w) {}
  static BT::PortsList providedPorts() { return {BT::InputPort<std::string>("cmd")}; }
  NodeStatus tick() override {
    const std::string cmd = getInput<std::string>("cmd").value();
    w_->gripper(cmd);
    if (cmd == "close") w_->log("tree", "gripper: close");
    return NodeStatus::SUCCESS;
  }
private:
  World * w_;
};

// Wait for the firmware to report that the gripper holds a crate.
class CheckGrab : public BT::StatefulActionNode {
public:
  CheckGrab(const std::string & n, const BT::NodeConfig & c, World * w) : StatefulActionNode(n, c), w_(w) {}
  static BT::PortsList providedPorts() {
    return {BT::InputPort<double>("timeout", 3.0, "seconds"),
            BT::InputPort<bool>("fail_on_timeout", false, "return FAILURE on timeout"),
            BT::OutputPort<bool>("holding")};
  }
  NodeStatus onStart() override {
    since_ = w_->t;
    return onRunning();
  }
  NodeStatus onRunning() override {
    if (w_->firmware_report() == "holding") {
      w_->log("tree", "grab checked: holding");
      setOutput("holding", true);
      return NodeStatus::SUCCESS;
    }
    if (w_->t - since_ >= getInput<double>("timeout").value() - 1e-9) {
      if (getInput<bool>("fail_on_timeout").value()) {
        w_->log("tree", "grab checked: timed out (no crate)");
        setOutput("holding", false);
        return NodeStatus::FAILURE;
      }
      w_->log("tree", "grab checked: no report yet, carrying on");  // don't block the match
      setOutput("holding", true);
      return NodeStatus::SUCCESS;
    }
    return NodeStatus::RUNNING;
  }
  void onHalted() override {}
private:
  World * w_;
  double since_ = 0.0;
};

// Wait for the firmware to report that the gripper is open.
class CheckOpen : public BT::StatefulActionNode {
public:
  CheckOpen(const std::string & n, const BT::NodeConfig & c, World * w) : StatefulActionNode(n, c), w_(w) {}
  static BT::PortsList providedPorts() { return {}; }
  NodeStatus onStart() override { return onRunning(); }
  NodeStatus onRunning() override {
    if (w_->firmware_report() != "open") return NodeStatus::RUNNING;
    return NodeStatus::SUCCESS;
  }
  void onHalted() override {}
private:
  World * w_;
};

// Count the points of a delivered crate in the robot's own score, kept on the blackboard.
class AddScore : public BT::SyncActionNode {
public:
  AddScore(const std::string & n, const BT::NodeConfig & c, World * w) : SyncActionNode(n, c), w_(w) {}
  static BT::PortsList providedPorts() {
    return {BT::InputPort<std::string>("crate"), BT::BidirectionalPort<bool>("holding"),
            BT::BidirectionalPort<int>("score")};
  }
  NodeStatus tick() override {
    const std::string crate = getInput<std::string>("crate").value();
    if (!getInput<bool>("holding").value()) return NodeStatus::FAILURE;
    const int score = getInput<int>("score").value() + w_->crates.at(crate).points;
    setOutput("score", score);
    setOutput("holding", false);
    w_->log("tree", "delivered crate " + crate + ": score " + std::to_string(score));
    return NodeStatus::SUCCESS;
  }
private:
  World * w_;
};

inline void register_nodes(BT::BehaviorTreeFactory & f, World * w) {
  f.registerNodeType<NextTask>("NextTask", w);
  f.registerNodeType<GoTo>("GoTo", w);
  f.registerNodeType<Gripper>("Gripper", w);
  f.registerNodeType<CheckGrab>("CheckGrab", w);
  f.registerNodeType<CheckOpen>("CheckOpen", w);
  f.registerNodeType<AddScore>("AddScore", w);
}
