// race.cpp: two threads add 1 to the same counter, a million times each.
#include <cstdio>
#include <thread>

int counter = 0;

void work() {
  for (int i = 0; i < 1000000; ++i) {
    counter++;
  }
}

int main() {
  std::thread a(work), b(work);   // start two threads, both running work()
  a.join();                       // wait for both to finish
  b.join();
  std::printf("expected 2000000, got %d\n", counter);
}
