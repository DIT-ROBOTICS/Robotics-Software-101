// crash.c: write through a bad pointer.
#include <stdio.h>

int main(void) {
  int *p = (int *)16;         // an address this process was never given
  printf("writing to %p ...\n", (void *)p);
  fflush(stdout);
  *p = 42;                    // the CPU stops here, and the kernel ends the process
  printf("still alive?\n");
  return 0;
}
