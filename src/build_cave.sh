#!/bin/sh
# Assemble cave.S en cave.bin. Outils LLVM du NDK dans le PATH.
set -e
clang --target=aarch64-linux-android31 -c cave.S -o cave.o
ld.lld -m aarch64linux --section-start=.text=0x18a4bc \
  --defsym=plt_GetInstance=0xabcf0 --defsym=plt_ReloadPara=0xa93b0 \
  --defsym=plt_SetLPFLevel=0xb1540 --defsym=plt_SetLPFProp=0xa9590 \
  --defsym=hwlpf=0xa29f88 --defsym=zero=0x459e40 \
  --defsym=gp_done=0x19d2e4 --defsym=gp_clear=0x19d2dc --defsym=gp_blend=0x19d23c \
  -e cave1 cave.o -o cave.elf
llvm-objcopy -O binary -j .text cave.elf cave.bin
rm -f cave.o cave.elf
