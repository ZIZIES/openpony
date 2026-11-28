#!/bin/bash
make clean && make CC=x86_64-elf-gcc && qemu-system-x86_64 -drive format=raw,file=disk.img -serial stdio -no-reboot
