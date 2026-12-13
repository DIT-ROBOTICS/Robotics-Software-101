// side_status: two threads share one blackboard entry (Part 2). A real BehaviorTree.CPP
// Blackboard; the entry "side_status" is a list of 4 slots, one per side of the robot.
//
//   ros2 run match_demo side_status getset   # each update: locked get(), change, locked set()
//   ros2 run match_demo side_status trace    # the same, slowed down: one lost update, step by step
//   ros2 run match_demo side_status locked   # each update holds the entry's lock: getAnyLocked()
//   ros2 run match_demo side_status trace_locked  # the same moments as trace, with getAnyLocked()
//   ros2 run match_demo side_status order    # both threads update the SAME slot, 1000 times
//   ros2 run match_demo side_status rule     # the same, with a game-logic rule
#include <atomic>
#include <chrono>
#include <cstdio>
#include <string>
#include <thread>
#include <vector>
#include <behaviortree_cpp/blackboard.h>

using namespace std::chrono_literals;
using Sides = std::vector<int>;
static const int N = 100000;  // updates per thread

// ---- levels 1 and 2: each thread counts its own marks in its own slots ---------------------
// firmware marks sides 0 and 1, the tree marks sides 2 and 3. Nobody touches the other's slots.

void mark_getset(BT::Blackboard & bb, int slot) {
  Sides s = bb.get<Sides>("side_status");  // locked inside BT.CPP: a copy comes out
  s[slot] += 1;                            // the change, on our copy: no lock held here
  bb.set("side_status", s);                // locked inside BT.CPP: our whole copy goes in
}

void mark_locked(BT::Blackboard & bb, int slot) {
  auto any = bb.getAnyLocked("side_status");  // takes the entry's lock, holds it...
  any->castPtr<Sides>()->at(slot) += 1;       // ...while we change the value in place
}                                              // the lock is released here, when `any` ends

void count_marks(bool locked) {
  auto bb = BT::Blackboard::create();
  bb->set("side_status", Sides{0, 0, 0, 0});
  auto work = [&](int first) {
    for (int i = 0; i < N; ++i) {
      if (locked) mark_locked(*bb, first + i % 2);
      else mark_getset(*bb, first + i % 2);
    }
  };
  std::thread firmware(work, 0), tree(work, 2);
  firmware.join(); tree.join();
  Sides s = bb->get<Sides>("side_status");
  int total = s[0] + s[1] + s[2] + s[3];
  std::printf("sides [%d, %d, %d, %d]: %d marks of %d, %d lost\n",
              s[0], s[1], s[2], s[3], total, 2 * N, 2 * N - total);
}

// ---- one lost update, slowed down so it happens on cue ------------------------------------
void trace(bool locked) {
  auto bb = BT::Blackboard::create();
  bb->set("side_status", Sides{0, 0, 0, 0});
  auto t0 = std::chrono::steady_clock::now();
  auto ms = [&] { return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count(); };
  auto show = [](const Sides & s) { return "[" + std::to_string(s[0]) + ", " + std::to_string(s[1]) + ", " +
                                    std::to_string(s[2]) + ", " + std::to_string(s[3]) + "]"; };
  auto mark = [&](const char * who, int slot, std::chrono::milliseconds before, std::chrono::milliseconds gap) {
    std::this_thread::sleep_for(before);
    if (locked) {  // slowed down for the demo: never sleep while holding a lock in real code
      std::printf("%4.0f ms  %-8s getAnyLocked() asks for the lock\n", ms(), who);
      auto any = bb->getAnyLocked("side_status");
      Sides & s = *any->castPtr<Sides>();
      std::printf("%4.0f ms  %-8s has the lock, reads %s\n", ms(), who, show(s).c_str());
      s[slot] += 1;
      std::this_thread::sleep_for(gap);
      std::printf("%4.0f ms  %-8s writes %s, lets go of the lock\n", ms(), who, show(s).c_str());
      return;
    }
    Sides s = bb->get<Sides>("side_status");
    std::printf("%4.0f ms  %-8s get()  reads  %s\n", ms(), who, show(s).c_str());
    s[slot] += 1;
    std::this_thread::sleep_for(gap);
    bb->set("side_status", s);
    std::printf("%4.0f ms  %-8s set()  writes %s\n", ms(), who, show(s).c_str());
  };
  std::thread firmware(mark, "firmware", 0, 0ms, 20ms);
  std::thread tree(mark, "tree", 2, 10ms, 20ms);
  firmware.join(); tree.join();
  Sides f = bb->get<Sides>("side_status");
  std::printf("final: %s%s\n", show(f).c_str(), f[0] == 0 ? ", firmware's mark on side 0 is gone" : ", both marks kept");
}

// ---- level 3: two updates to the same slot that disagree ----------------------------------
enum Status { UNKNOWN = -1, EMPTY = 0, OCCUPIED = 1 };
enum Source { TIMEOUT_GUESS = 0, FIRMWARE_REPORT = 1 };
struct Report { int status = UNKNOWN; int task = 0; int source = TIMEOUT_GUESS; };

// Game-logic rule: a report about an older task is ignored; for the same task, a firmware
// report beats a timeout guess. Applied while holding the entry's lock.
void report(BT::Blackboard & bb, int slot, Report r, bool rule) {
  auto any = bb.getAnyLocked("side_reports");
  Report & cur = any->castPtr<std::vector<Report>>()->at(slot);
  if (rule) {
    if (r.task < cur.task) return;                                        // stale
    if (r.task == cur.task && r.source < cur.source) return;              // weaker source
  }
  cur = r;
}

void order(bool rule) {
  int empty = 0, occupied = 0;
  for (int round = 0; round < 1000; ++round) {
    auto bb = BT::Blackboard::create();
    bb->set("side_reports", std::vector<Report>(4));
    std::atomic<int> ready{0};
    auto go = [&](Report r) {
      ready++; while (ready < 2) {}  // start together
      report(*bb, 2, r, rule);
    };
    // task 7 put a crate down on side 2. The tree's check timed out and guesses OCCUPIED;
    // the firmware's late report says EMPTY. Both arrive at about the same moment.
    std::thread tree(go, Report{OCCUPIED, 7, TIMEOUT_GUESS});
    std::thread firmware(go, Report{EMPTY, 7, FIRMWARE_REPORT});
    tree.join(); firmware.join();
    auto any = bb->getAnyLocked("side_reports");
    (any->castPtr<std::vector<Report>>()->at(2).status == EMPTY ? empty : occupied)++;
  }
  std::printf("side 2 after 1000 rounds: EMPTY %d times, OCCUPIED %d times\n", empty, occupied);
}

int main(int argc, char ** argv) {
  const std::string mode = argc > 1 ? argv[1] : "getset";
  if (mode == "getset") count_marks(false);
  else if (mode == "locked") count_marks(true);
  else if (mode == "trace") trace(false);
  else if (mode == "trace_locked") trace(true);
  else if (mode == "order") order(false);
  else if (mode == "rule") order(true);
  else { std::fprintf(stderr, "unknown mode %s\n", mode.c_str()); return 1; }
  return 0;
}
