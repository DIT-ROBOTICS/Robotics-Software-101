// reader.c: read bytes from a "serial port" (here a named pipe) in one of two ways.
//   ./reader poll  /tmp/port    keep asking "anything yet?" in a loop
//   ./reader block /tmp/port    call read() and let the kernel wake us when bytes arrive
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(int argc, char **argv) {
  int polling = argc > 1 && strcmp(argv[1], "poll") == 0;
  int fd = open(argc > 2 ? argv[2] : "/tmp/port", O_RDONLY);  // waits until the sender is there
  if (polling) fcntl(fd, F_SETFL, O_NONBLOCK);  // from now on, read() never waits
  char buf[64];
  long asked = 0, got = 0;
  for (;;) {
    ssize_t n = read(fd, buf, sizeof buf);
    asked++;
    if (n > 0) got += n;
    else if (n == 0) break;                       // the sender closed the port
    else if (errno != EAGAIN) { perror("read"); return 1; }
    // polling: EAGAIN means "nothing yet", so we loop and ask again at once
  }
  printf("%s: got %ld bytes, called read() %ld times\n", polling ? "poll" : "block", got, asked);
  return 0;
}
