# openpony

A small x86-64 operating system in NASM and C, with its own bootstrapper (canterlot).
Pid 0 is a shell on a tty. There is no separate userspace.

Version 0.0.1, not finished. Runs in QEMU.

## Build

Void Linux:

```
sudo xbps-install -S base-devel git nasm qemu
make run
```

Debian, Ubuntu:

```
sudo apt install build-essential git nasm qemu-system-x86 qemu-system-gui
make run
```

macOS:

```
brew install nasm qemu x86_64-elf-gcc x86_64-elf-binutils
./build_macos.sh
```

This builds `disk.img` and opens it in QEMU. Type `help` for the commands.

## Add a program

Put a C file in `builtins/` and build again. The file name is the command name.

```c
// help: say hi to someone
#include "basic.h"

int main(int argc, char *argv[]) {
    printf("hi %s\n", argc > 1 ? argv[1] : "stranger");
    return 0;
}
```

Bigger programs get a folder with a `main.c` in it, like `builtins/sha256/`.

## Layout

| Path | What |
| --- | --- |
| `canterlot/` | stage 1 and stage 2 of the boot |
| `kernel/` | entry, console, keyboard, shell |
| `lib/`, `include/` | small libc, `basic.h` |
| `builtins/` | shell commands |
| `docs/` | website |

## License

BSD 2-Clause, see [LICENSE](LICENSE).
`builtins/sha256/sha256.c` and `sha256.h` are by Brad Conte, modified for openpony.
