// late.c: ask to sleep 1 ms, 2000 times, and measure how late each wake-up is.
#include <stdio.h>
#include <time.h>

static double now_ms(void) {
  struct timespec t;
  clock_gettime(CLOCK_MONOTONIC, &t);
  return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

int main(void) {
  double worst = 0, sum = 0;
  int n = 2000;
  for (int i = 0; i < n; i++) {
    double start = now_ms();
    struct timespec one_ms = {0, 1000000};
    nanosleep(&one_ms, NULL);
    double late = now_ms() - start - 1.0;   // how much longer than 1 ms it took
    sum += late;
    if (late > worst) worst = late;
  }
  printf("average late %.3f ms, worst %.3f ms\n", sum / n, worst);
  return 0;
}
