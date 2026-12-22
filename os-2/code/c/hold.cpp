// hold.cpp: two threads take turns holding a lock for 1 ms, 200 times each.
// ./hold mutex   waits by sleeping        ./hold spin   waits by spinning
// Compare real time (the same) with user + sys, the CPU time spent.
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <mutex>
#include <thread>

std::mutex m;
std::atomic_flag taken = ATOMIC_FLAG_INIT;
bool spin;

void lock()   { if (spin) while (taken.test_and_set(std::memory_order_acquire)) { } else m.lock(); }
void unlock() { if (spin) taken.clear(std::memory_order_release); else m.unlock(); }

void work() {
  for (int i = 0; i < 200; ++i) {
    lock();
    std::this_thread::sleep_for(std::chrono::milliseconds(1));   // "work" while holding the lock
    unlock();
  }
}

int main(int argc, char **argv) {
  spin = argc > 1 && std::strcmp(argv[1], "spin") == 0;
  std::thread a(work), b(work);
  a.join();
  b.join();
  std::printf("%s: done\n", spin ? "spin" : "mutex");
}
