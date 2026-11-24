	.section .data
	.extern arr

	.section .text
	.global _start

_start:
	mov arr(%rip),%rdi
	mov $60,%rax
	syscall
