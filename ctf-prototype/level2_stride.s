/* Each record has an unsigned tag, an unsigned count, and an unsigned reading.
   The high byte of each reading is significant. */
        .section .rodata
        .balign 4
records:
        .byte  'N', 0
        .short 14
        .long  0x12345678
        .byte  'E', 0
        .short 305
        .long  0x8abcde01
        .byte  'S', 0
        .short 72
        .long  0x9241be03
        .byte  'W', 0
        .short 501
        .long  0x3715c092

        .text
        .globl puzzle
        .type puzzle, @function
puzzle:
        push    %rbx
        lea     records(%rip), %rbx
        mov     $RECORD_INDEX, %ecx
read_record:
        movzbl  (%rbx,%rcx,8), %edi
        movzwl  2(%rbx,%rcx,8), %esi
        mov     4(%rbx,%rcx,8), %edx
        lea     4(%rbx,%rcx,8), %rax
        sub     %rbx, %rax
        pop     %rbx
        ret
        .size puzzle, . - puzzle
        .section .note.GNU-stack,"",@progbits
