// race_spin.cpp: race.cpp with a home-made spinlock around counter++.
#include <atomic>
#include <cstdio>
#include <thread>

int counter = 0;
std::atomic_flag taken = ATOMIC_FLAG_INIT;      // CHANGED: the lock is one shared flag

void lock()   { while (taken.test_and_set(std::memory_order_acquire)) { } }  // set it; if it was already set, try again
void unlock() { taken.clear(std::memory_order_release); }

void work() {
  for (int i = 0; i < 1000000; ++i) {
    lock();                                     // CHANGED
    counter++;
    unlock();                                   // CHANGED
  }
}

int main() {
  std::thread a(work), b(work);
  a.join();
  b.join();
  std::printf("expected 2000000, got %d\n", counter);
}
