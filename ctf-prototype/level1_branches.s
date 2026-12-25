/* One raw input byte. The checker handles conversion from decimal or hex. */
        .section .rodata
ok_msg: .ascii "Gate passed.\n"
ok_len = . - ok_msg
no_msg: .ascii "Gate locked.\n"
no_len = . - no_msg

        .bss
input:  .skip 1

        .text
        .globl _start
_start:
        xor     %eax, %eax
        xor     %edi, %edi
        lea     input(%rip), %rsi
        mov     $1, %edx
        syscall
        cmp     $1, %rax
        jne     .Llocked
        movzbl  input(%rip), %edi
        call    check_gate
        test    %eax, %eax
        jz      .Llocked

        lea     ok_msg(%rip), %rsi
        mov     $ok_len, %edx
        xor     %r8d, %r8d
        jmp     .Lreport
.Llocked:
        lea     no_msg(%rip), %rsi
        mov     $no_len, %edx
        mov     $1, %r8d
.Lreport:
        mov     $1, %eax
        mov     $1, %edi
        syscall
        mov     %r8d, %edi
        mov     $60, %eax
        syscall

/* Assemble the target once. Use a wider accumulator so no bits fall off. */
        .set target, GATE_BYTE
        .rept 3
        .set target, (target << 1) ^ 0x35
        .endr

        .type check_gate, @function
check_gate:
        cmp     $-16, %dil
        jge     .Lfail
        cmp     $0xb0, %dil
        jb      .Lfail
        movzbl  %dil, %eax
        mov     $3, %ecx
.Lmix:
        shl     $1, %eax
        xor     $0x35, %eax
        dec     %ecx
        jne     .Lmix
        cmp     $target, %eax
        sete    %al
        movzbl  %al, %eax
        ret
.Lfail:
        xor     %eax, %eax
        ret
        .size check_gate, . - check_gate
        .section .note.GNU-stack,"",@progbits
