# CS201 · Capture log

Name or team ______________________   Build or date ______________________

Complete only your assigned levels. For each, save the flag, the command
that gave you your evidence and the short explanation below. A sketch or
an annotated debugger excerpt is fine. The extra **Try it** prompts in
the [guide](README.md) are optional.

## 0 · The quiet syscall

Flag ________   Command ________

| Just before | %rax | %rdi | %rsi | %rdx |
|---|---|---|---|---|
| write | | | | |
| exit | | | unused | unused |

Status bytes in increasing address order ________   Shell status ________

How do the bytes explain the two different numbers?

## 1 · The AT&T trap

Flag ________   Command ________

| Failure jump | Signed or unsigned? | Which inputs continue? |
|---|---|---|
| jge | | |
| jb | | |

Which bytes survive both checks? ________

Starting byte ________ → round 1 ________ → round 2 ________ → round 3 ________

Show how your chosen byte satisfies both comparisons.

## 2 · Stride and structure

Flag ________   Command ________

Fill each position with the field it belongs to or mark it as padding.

| Byte within record | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Field | | | | | | | | |

Index ______ × stride ______ + field displacement ______ = offset ______

Four bytes in memory order ________   Unsigned reading ________

## 3 · The clobbered frame

Flag ________   Command ________

Fill in the slot roles and values. You can leave unused contents blank.
Each column is relative to that call's own frame pointer.

| Position | Role | First call | Second call |
|---|---|---|---|
| %rbp + 8 | | | |
| %rbp | | | |
| %rbp − 8 | | | |
| %rbp − 16 | | | |

First %rbp ______ minus second %rbp ______ = ______ bytes

One return step · Child result ______ × saved value ______ = ______

What was in %rdi at that step? Why read the saved value?

## 4 · Beyond the buffer

Flag ________   Command ________

Sketch the frame relative to pack's %rbp. Mark name, route, the saved
frame pointer and the return address.

| Test | Number of letters | Bytes including NUL | Result |
|---|---|---|---|
| Longest label that fits | | | |
| One more letter | | | |

How does the length check protect the next field?

## 5 · No symbols, no problem

Flag ________   Command ________

Jump line from objdump ________

File offset = ______ (.text Off) + (______ (jump address) − ______ (.text Address))

Matching bytes from xxd ________

## 6 · Who answered the call?

Flag ________   Command ________

| First-use order | Call in main | Matching loader line | Library filename |
|---|---|---|---|
| 1 | | | |
| 2 | | | |

Which listing tells you when the loader first resolved each call?

## 7 · Five addresses in one process

Flag ________   Command ________

Use a single run. Mark the permissions from the live process and compare
them with the ELF flags.

| Sample | Address | Start–end | Permissions | LOAD or GNU_STACK flags |
|---|---|---|---|---|
| .text | | | | |
| .rodata | | | | |
| .data | | | | |
| .bss | | | | |
| stack | | | | |

Which samples can the program write to? Can it execute instructions
from any of those same pages?

## 8 · The broken accountant

Flag ________   Edited file ________

| First bill | %rdi | %rsi | %rax | Where can you recover the fee? |
|---|---|---|---|---|
| Before calling rate | | | | |
| After returning from rate | | | | |

Show the expected total, the starter's total and the result after your
repair. Which calling convention rule explains the discrepancy?

## 9 · The vanishing delivery

Flag ________   Edited file ________

List the operations in time order, one operation per row. Label the
first release by each worker.

| Step | Worker bringing 3 | Worker bringing 7 | Shared total |
|---|---|---|---|
| Start | | | 10 |
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |

Mark the critical section in your repair. Why does either order work now?

## 10 · The missing labels

Flag ________   Edited file ________

| Case | Allocations that succeeded | Who releases each? | Live blocks after cleanup |
|---|---|---|---|
| Create and drop | | | |
| First allocation fails | | | |
| Second allocation fails | | | |

Which pointer is borrowed? Explain how the original code could print
the right label and still leak memory.
