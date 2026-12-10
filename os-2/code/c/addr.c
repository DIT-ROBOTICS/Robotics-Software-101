// addr.c: two processes, one address, two different values.
// fork() makes a copy of this process. Both copies print where `x` lives and what it holds.
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int x = 1;

int main(void) {
  if (fork() == 0) {          // the child
    x = 2;
    printf("child  (PID %d): x = %d, stored at %p\n", getpid(), x, (void *)&x);
    return 0;
  }
  wait(NULL);                 // the parent waits for the child, then prints
  printf("parent (PID %d): x = %d, stored at %p\n", getpid(), x, (void *)&x);
  return 0;
}
