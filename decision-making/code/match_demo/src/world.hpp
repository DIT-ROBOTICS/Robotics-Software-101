// world.hpp: the simulated match that the toy robot plays in. Not robot code: it stands in for
// the field, the rival robot, our firmware and the referee, so the behavior tree has something to
// talk to. Time is simulated: one step is 0.1 s of match time, however fast the computer runs it.
#pragma once
#include <cmath>
#include <cstdio>
#include <map>
#include <string>
#include <vector>

struct Point { double x, y; };

inline double dist(Point a, Point b) { return std::hypot(a.x - b.x, a.y - b.y); }

struct Crate {
  Point at;
  int points;
  enum State { ON_FIELD, OURS, DELIVERED, TAKEN_BY_RIVAL } state = ON_FIELD;
};

class World {
public:
  // ---- the field: 3 x 2 m, our zone on the left -------------------------------------------
  const Point start{0.40, 1.00};
  const Point zone{0.40, 1.00};          // where crates are delivered
  std::map<std::string, Crate> crates{
      {"A", {{0.80, 1.50}, 10}},
      {"B", {{1.50, 1.00}, 10}},
      {"C", {{1.20, 0.40}, 10}},
      {"D", {{2.20, 1.60}, 20}},
      {"E", {{0.90, 1.70}, 10}},
      {"F", {{2.40, 0.50}, 20}},
      {"G", {{1.80, 0.30}, 15}},
      {"H", {{2.60, 1.40}, 20}},
  };
  static constexpr double match_length = 100.0;  // seconds
  static constexpr double speed = 0.25;           // our robot, m/s

  double t = 0.0;            // match time, s
  bool started = false;
  Point robot = start;

  // ---- logging: one line per event, with the match time ---------------------------------
  void log(const char * who, const std::string & msg) const {
    std::printf("[%5.1f] %-6s %s\n", t, who, msg.c_str());
  }

  // ---- navigation: drive straight to a point at a fixed speed ---------------------------
  // Like a ROS action client: each goal gets an id, and you can cancel one goal or all of them.
  int drive_to(Point goal) { nav_goal_ = goal; driving_ = true; return ++goal_id_; }
  bool arrived() const { return !driving_; }
  void cancel_goal(int id) { if (id == goal_id_) driving_ = false; }  // only if still the current goal

  // ---- the firmware: one gripper -------------------------------------------------------
  // "close": after 1.0 s, if the gripper's sensor feels a crate, it reports "holding".
  //          With nothing to grab, it closes on air and reports nothing.
  // "open":  after 0.5 s it reports "open". Whatever was in the gripper is now on the field.
  void gripper(const std::string & cmd) {
    fw_cmd_ = cmd; fw_done_at_ = t + (cmd == "close" ? 1.0 : 0.5); fw_report_.clear();
  }
  std::string firmware_report() const { return fw_report_; }

  // ---- the rival: drives to crate B, takes it, drives home -------------------------------
  Point rival{2.60, 1.00};
  bool rival_on = true;   // --no-rival: the rival stays at home

  // ---- the points of the crates really in our zone (what a referee would count) ------------
  int referee_score() const {
    int s = 0;
    for (auto & [name, c] : crates) if (c.state == Crate::DELIVERED) s += c.points;
    return s;
  }

  // Advance the world by dt seconds.
  void step(double dt) {
    t = std::round((t + dt) * 1000.0) / 1000.0;
    if (!started) return;
    // our robot
    if (driving_) {
      double d = dist(robot, nav_goal_);
      if (d <= speed * dt) { robot = nav_goal_; driving_ = false; }
      else { robot.x += (nav_goal_.x - robot.x) / d * speed * dt;
             robot.y += (nav_goal_.y - robot.y) / d * speed * dt; }
    }
    // the firmware finishes its command
    if (!fw_cmd_.empty() && t >= fw_done_at_ - 1e-9) {
      if (fw_cmd_ == "close") {
        for (auto & [name, c] : crates) {
          if (c.state == Crate::ON_FIELD && dist(c.at, robot) < 0.05) {
            c.state = Crate::OURS; fw_report_ = "holding";
          }
        }
      } else {  // open
        for (auto & [name, c] : crates) {
          if (c.state == Crate::OURS) {
            c.at = robot;
            c.state = dist(robot, zone) < 0.05 ? Crate::DELIVERED : Crate::ON_FIELD;
            if (c.state == Crate::ON_FIELD) log("sim", "(crate " + name + " falls on the field, outside our zone)");
          }
        }
        fw_report_ = "open";
      }
      fw_cmd_.clear();
    }
    if (rival_on) step_rival(dt);
  }

private:
  Point nav_goal_{};
  bool driving_ = false;
  int goal_id_ = 0;
  std::string fw_cmd_, fw_report_;
  double fw_done_at_ = 0.0;

  int rival_phase_ = 0;   // 0: to B, 1: grabbing, 2: home, 3: done
  double rival_wait_ = 0.0;
  void step_rival(double dt) {
    const double v = 0.3;
    Point target = rival_phase_ == 0 ? crates["B"].at : Point{2.60, 1.00};
    if (rival_phase_ == 0 || rival_phase_ == 2) {
      double d = dist(rival, target);
      if (d <= v * dt) { rival = target; rival_phase_++; rival_wait_ = 1.0; }
      else { rival.x += (target.x - rival.x) / d * v * dt; rival.y += (target.y - rival.y) / d * v * dt; }
    } else if (rival_phase_ == 1) {
      rival_wait_ -= dt;
      if (rival_wait_ <= 0 && crates["B"].state == Crate::ON_FIELD) {
        crates["B"].state = Crate::TAKEN_BY_RIVAL;
        log("sim", "(the rival takes crate B)");
      }
      if (rival_wait_ <= 0) rival_phase_ = 2;
    }
  }
};
