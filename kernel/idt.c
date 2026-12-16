#include "idt.h"

static struct idt_entry idt[256];

void idt_init(void) {
    struct idt_ptr ptr;
    ptr.lim = sizeof(idt) - 1;
    ptr.base = (u64)idt;
    __asm__ volatile (
        "lidt %0"
        ::
        "m"(ptr)
    );
}