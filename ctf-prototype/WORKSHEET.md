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

# The Great Cedar Station Outage · Shipment 41

Use `./ctf evidence N` to read each record. Complete only assigned levels.
For each repair save one failing example, the change and your rerun.

## 11 · Some Assembly Required

Flag ________   File ________

| After receive | Pending A | Pending B | Commands emitted on this step |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |

How many recount commands crossed the wire? What would prove acceptance?
What happens on a disconnect or on the seventeenth payload byte?

## 12 · The Last Message

Flag ________   File ________

| Process | Pipe descriptors after fork | Descriptors after setup | At the attempted EOF read |
|---|---|---|---|
| Relay | | | |
| Probe | | | |
| Auditor | | | |

Identify the remaining writer in both runs. What is that process waiting
for? Explain why receiving the last intended byte doesn't suffice.

## 13 · The Missing Shipment

Flag ________

| Bins | 0–2 | 3–5 | 6–8 | 9–11 | 12–14 | 15–17 | 18–20 | 21–23 |
|---|---|---|---|---|---|---|---|---|
| DONE ticks | | | | | | | | |
| Crews | | | | | | | | |

Total inspections ______   Distinct bins ______   First repeat ______   First gap ______

What would an array-wide check catch? What remains unknown about the cause?

## 14 · Everybody Is Waiting

Flag ________

| Sample | Packer needs | Recorder needs | Possible next action or cycle |
|---|---|---|---|
| A | | | |
| B | | | |
| C | | | |
| D | | | |

Draw the earliest closed wait cycle. Give one common acquisition order
and identify the edge it rules out.

## 15 · The Ghost Writer

Flag ________

| Mode | Pending before fork | Copies pending just after fork | Alarm lines eventually printed |
|---|---|---|---|
| line | | | |
| full | | | |
| flush | | | |
| full with one more fork in each process | | | |

Which observation would distinguish two independent alarm calls from a
duplicated output buffer?

## 16 · The Fastest Route

Flag ________

Trace the first four column accesses as index → block → set → hit or miss.

| Order | Model misses | Real checksum | Observed times |
|---|---|---|---|
| Rows | | | |
| Columns | | | |
| Tiles | | Model only | Model only |

What did the real timing establish? What does the timestamp rule out?

## 17 · Return to Sender

Flag ________   File ________

| Call | Starting offset | Requested length | Result | Next action |
|---|---|---|---|---|
| Report, first | | | | |
| Report, second | | | | |

Extend this table for the interrupted test. What information could the
desk recover from the original partial report?

## 18 · Borrowed Time

Flag ________   File ________

| Function | First diagnostic in your code | Owner or active borrow | Repair |
|---|---|---|---|
| archive | | | |
| stamp | | | |
| tag | | | |

Compare the lifetime of the returned tag to a C allocation. When was
this program written relative to the outage?

## Shift handoff

Before running `verdict`, cite a specific record for each claim.

| Question | Level | Evidence and time |
|---|---|---|
| Why request a recount? | | |
| Why did publication freeze? | | |
| Why did automatic recovery stall? | | |
| Why did the alarm appear twice? | | |

Which observation first pointed you in the wrong direction? What changed
your mind? Name one fix that would prevent the freeze and a separate one
that would improve the report delivered to the desk.
