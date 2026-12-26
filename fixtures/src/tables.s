// A table between two functions, which the assembler marks as data for each system in its own way.
.text
.globl start
.globl _start
.p2align 2
start:
_start:
    mov w0, #1
    ret
#ifdef __APPLE__
.data_region jt32
#endif
.rept 40
    .word 0x01020304
.endr
#ifdef __APPLE__
.end_data_region
#else
.type named, %object
named:
.quad 1, 2, 3
.size named, 24
#endif
.globl after
.globl _after
after:
_after:
    mov w0, #2
    ret
