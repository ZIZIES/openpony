bits 64
global _start
extern kmain
extern __bss_start
extern __bss_end

section .text.entry
_start:
    mov rsp, 0x90000
    mov rdi, __bss_start
    mov rcx, __bss_end
    sub rcx, rdi
    mov al, 0
    cld
    rep stosb
    call kmain
.hang:
    hlt
    jmp .hang