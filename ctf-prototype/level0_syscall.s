/* Lecture 4. The station sends one line and leaves a two-byte status. */
        .section .rodata
banner: .ascii  "Station "
        .ascii  STATION
        .ascii  " reporting in.\n"
banner_len = . - banner
status: .word   STATUS_WORD

        .text
        .globl _start
        .type _start, @function
_start:
        mov     $1, %rax
        mov     $1, %rdi
        lea     banner(%rip), %rsi
        mov     $banner_len, %rdx
send_banner:
        syscall

        lea     status(%rip), %rbx
        movzwl  (%rbx), %edi
        mov     $60, %rax
sign_off:
        syscall
        .size _start, . - _start
        .section .note.GNU-stack,"",@progbits
