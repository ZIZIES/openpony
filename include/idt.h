#ifndef IDT

#include "types.h"

struct idt_entry {
    u16 handler_addr_low;
    u16 seg_selector;
    u8 ist;
    u8 flags;
    u16 handler_addr_mid;
    u32 handler_addr_high;
    u32 res;
} __attribute__((packed)) ;

struct idt_ptr {
    u16 lim;
    u64 base;
} __attribute__((packed)) ;

void idt_init();

#define IDT

#endif