# Driver only. Give each callee-saved register a known value and verify
# that invoice leaves the caller's values intact, including the frame pointer.
        .text
        .globl checked_invoice
        .type checked_invoice, @function
checked_invoice:
        push    %rbp
        push    %rbx
        push    %r12
        push    %r13
        push    %r14
        push    %r15
        sub     $8, %rsp
        mov     %rsp, %rbp
        mov     $101, %ebx
        mov     $102, %r12d
        mov     $103, %r13d
        mov     $104, %r14d
        mov     $105, %r15d
        call    invoice
        cmp     %rsp, %rbp
        jne     .Lbad
        cmp     $101, %rbx
        jne     .Lbad
        cmp     $102, %r12
        jne     .Lbad
        cmp     $103, %r13
        jne     .Lbad
        cmp     $104, %r14
        jne     .Lbad
        cmp     $105, %r15
        je      .Lrestore
.Lbad:
        movq    $1, clobbered(%rip)
.Lrestore:
        add     $8, %rsp
        pop     %r15
        pop     %r14
        pop     %r13
        pop     %r12
        pop     %rbx
        pop     %rbp
        ret
        .size checked_invoice, .-checked_invoice
        .section .note.GNU-stack,"",@progbits
