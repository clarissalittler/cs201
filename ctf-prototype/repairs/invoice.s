# long invoice(long units, long fee)
# Return rate(units) + fee. The station sets the rate at run time.
        .text
        .globl invoice
        .type invoice, @function
invoice:
        push    %rbp
        mov     %rsp, %rbp
        sub     $16, %rsp

        call    rate
        add     %rsi, %rax

        leave
        ret
        .size invoice, .-invoice
        .section .note.GNU-stack,"",@progbits
