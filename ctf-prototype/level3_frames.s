/* Two results: spacing between adjacent product frames, then product. */
        .text
        .globl puzzle
        .type puzzle, @function
puzzle:
        push    %rbp
        mov     %rsp, %rbp
        mov     $DEPTH, %edi
        call    product
        xchg    %rax, %rdx
        pop     %rbp
        ret
        .size puzzle, . - puzzle

/* Return the running product in %rax and the deepest frame gap in %rdx.
   Every recursive call uses the same layout. */
        .type product, @function
product:
        push    %rbp
        mov     %rsp, %rbp
        sub     $16, %rsp
        mov     %rdi, -8(%rbp)
frame_ready:
        cmp     $1, %rdi
        je      .Lbase
        dec     %rdi
        call    product
after_child:
        imul    -8(%rbp), %rax
        jmp     .Ldone
.Lbase:
        mov     $1, %eax
        mov     (%rbp), %rdx
        sub     %rbp, %rdx
.Ldone:
        leave
        ret
        .size product, . - product
        .section .note.GNU-stack,"",@progbits
