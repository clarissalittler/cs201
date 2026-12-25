# Station library. Only the result in %rax is promised to the caller.
        .text
        .globl rate
        .type rate, @function
rate:
        incq    calls(%rip)
        lea     8(%rsp), %rax
        test    $15, %rax
        jz      .Laligned
        movq    $1, misaligned(%rip)
.Laligned:
        mov     price(%rip), %rsi
        mov     %rdi, %rax
        imul    %rsi, %rax
        # A future implementation could use any caller-saved register.
        xor     %edi, %edi
        xor     %ecx, %ecx
        xor     %edx, %edx
        xor     %r8d, %r8d
        xor     %r9d, %r9d
        xor     %r10d, %r10d
        xor     %r11d, %r11d
        ret
        .size rate, .-rate
        .section .note.GNU-stack,"",@progbits
