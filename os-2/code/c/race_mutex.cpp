// race_mutex.cpp: race.cpp with a mutex around counter++.
#include <cstdio>
#include <mutex>
#include <thread>

int counter = 0;
std::mutex m;                                   // CHANGED: one mutex, shared by both threads

void work() {
  for (int i = 0; i < 1000000; ++i) {
    std::lock_guard<std::mutex> lock(m);        // CHANGED: lock now, unlock at the closing brace
    counter++;
  }
}

int main() {
  std::thread a(work), b(work);
  a.join();
  b.join();
  std::printf("expected 2000000, got %d\n", counter);
}
