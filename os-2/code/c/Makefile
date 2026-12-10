# Build every plain C / C++ example: make
all: addr crash late race race_mutex reader
addr crash late reader: %: %.c ; gcc -O0 -o $@ $<
race race_mutex: %: %.cpp ; g++ -O0 -pthread -o $@ $<
clean: ; rm -f addr crash late race race_mutex reader
