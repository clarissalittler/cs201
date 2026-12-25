# Cedar Station · Repair shop

These are the standalone repairs for Levels 8–10. For the four repairs
connected to shipment 41 see [The Great Cedar Station Outage](OUTAGE.md).

Work in your own extracted copy with GCC, GNU ld and pthreads on x86-64
Linux. Run `./ctf open 8` from the shell to create your first editable
file in `work/`. Open it in your preferred editor. All three repairs use
the same cycle.

1. Predict what the first test should produce. Run `./ctf check 8`
   before editing. A failure on the starter is expected.
2. Find the first place where your prediction and the program diverge.
   Edit the **working copy**. Leave the station helpers in `repairs/` alone.
3. Save the file and run the same check again. Each check compiles your
   current source with its driver and runs a fresh executable. Read compiler
   errors from the top. A test that hangs stops after five seconds.
4. Keep the repaired file. Use `./ctf note 8 'your explanation'` or the
   worksheet to explain the failure. Change the number for other repairs.

Inside the console, omit `./ctf`. Use a second terminal for editing, or
quit and come back. Opening a repair again preserves your file. If you want
a fresh copy, rename your working file first and open the repair again.

## 8 · The broken accountant

After Lecture 6 · Edit `work/invoice.s` · Run `./ctf check 8`

The station changes its price per unit each day. A bill should charge
for the units delivered plus the fee agreed on when the order was placed.
A negative fee is a discount. The first order is four units at three each,
plus seven. Work out the bill before you run the tests.

**Contract** · The routine `invoice(long units, long fee)` must call
`rate(units)` exactly once and return its result plus the original fee.
Keep the station's rate calculation in the helper. Follow the calling
convention from class, including 16-byte stack alignment before `call`.

**Trace** · On entry, the two arguments arrive in %rdi and %rsi. Mark the
values the caller will still need after `call`. Check the last few lines
of `repairs/rate.s`. Which registers does that routine change? Its answer
arrives in %rax. Ignore the test counters at the top of the helper.

**Optional GDB run** · At the shell, after opening this level, use

```sh
gcc -g work/invoice.s repairs/rate.s repairs/registers.s repairs/invoice_test.c -o work/bill
gdb -nx -x .gdbinit ./work/bill
```

Inside GDB, use `break *invoice`, `run` and `display/i $pc`. Use
`stepi` until the next instruction is `call`. Compare
`info registers rdi rsi rax` before and after `nexti`, which runs the
called function and stops when it returns.

**Explain** · Trace the fee for the first order before and after the
call. What keeps it available in your repaired version?

## 9 · The vanishing delivery

After Lecture 11 · Edit `work/counter.c` · Run `./ctf check 9`

Two delivery crews are adding supplies to the same inventory. Starting
from 10, one brings 3 and the other brings 7. Sometimes the inventory
only reflects one of those deliveries. Each individual read and write
already holds a mutex. How can a delivery still disappear?

**Contract** · Each worker calls `credit(amount)` once. Use the four
helpers from `repairs/counter.h` to read once and write once per delivery.
Hold the station mutex whenever accessing the shared total. Return with
the mutex released. Keep the worker's amount local.

**Trace** · The helpers lock and unlock the same pthread mutex. For this
experiment the first worker to release it pauses **after** that first
release until the other worker has released it too. This makes the
starter fail reliably. Either worker can finish last. You don't have to
implement the pause. Draw two columns and fill in what each worker knows
when it first releases the mutex. Try both possible finishing orders.

**Explain** · Give one sequence that loses a delivery, including the two
values read and both writes. Which operations in your repair must happen
as a single critical section? Explain why your total is independent of
who finishes last.

## 10 · The missing labels

After Lecture 19 · Edit `work/label.c` · Run `./ctf check 10`

The station prints a label for each crate. The printed names look correct,
but the process keeps consuming memory. Trace the two allocations in
`make_label` and the cleanup in `drop_label`. The declaration of
`struct label` is in `repairs/label.h`.

**Contract** · Keep the two allocations, in order. The label owns its own
copy of the name. The input string belongs to the caller. Either allocation
may fail. On failure return NULL and release anything you already own.
On success the caller eventually passes the label to `drop_label`.
Release each owned block exactly once, with the containing label valid
until its contents have been released. Passing NULL must remain harmless.

**Trace** · The driver counts allocations and releases and can make either
allocation fail. It defers reclaiming released storage until the end of
each test so it can report repeated releases. A block is counted as gone
as soon as you call `free`. Start with two boxes, one for each potential
allocation. Cross out a box when released. An allocation that fails
never creates a box.

**Explain** · Compare normal destruction, failure of the first allocation
and failure of the second. Who owns each live block at each return point?
Why is it wrong to free the input string?
