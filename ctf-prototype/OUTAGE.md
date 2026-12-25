# The Great Cedar Station Outage

> **03:17 · North depot, night shift**
>
> I have twenty-four inspections on the board and a bin with its seal
> still on. I asked for a recount. Now the board won't change. The printer
> has given me the same alarm twice, and the report from the watchdog
> ends halfway through a sentence. Please tell me whether I should be
> looking for one problem or six.
>
> — Jo, receiving clerk

A supervisor brought the depot back online by hand at 03:22. Your job is
to account for those five minutes. The night crew kept eight records of
shipment 41. Some describe causes, some describe consequences, and some
are good reasons to doubt the first story you hear.

### Play a single record or follow the whole case

Start with `./ctf outage`. For a first investigation, try the following
at the shell. Inside the console leave off `./ctf`.

```sh
./ctf open 13
./ctf evidence 13
./ctf guide 13
```

Make a prediction before using the guide. `hint N` gives one of three
clues. In a repair, `open N` creates your personal file in `work/`.
Run `check N` once **before** editing. Keep the first failing example,
change your working copy and run the same check again. The original
files stay in `repairs/`. Use `note N TEXT` to record your reasoning.

Each successful check adds a finding to `outage`. You can solve the
records in any order. For a course-length playthrough, try 13, 14, 16,
12, 15, 11, 17 and 18 in lecture order. For a mystery night, start at
the frozen board in 14 and work outward. No live network connection
or running station service is needed. Level 18 alone requires Rust.

### Close the case

Use four **level numbers** in `./ctf verdict TRIGGER FREEZE RESTART ECHO`.
You need the four relevant findings. The other four records help test
alternative explanations. The verdict is a synthesis exercise within the
case and carries no extra flag.

1. Which record shows why the clerk had reason to request a recount?
2. Which record shows why the next publication could never complete?
3. Which record explains why the automatic restart could not finish?
4. Which record accounts for the second printed alarm?

Use `./ctf outage` to revisit the reconstruction. Recover all eight records
and confirm the verdict for the last entry in the station log. Include a
short argument in your notes. Cite one time, one disagreeing observation
and one intervention that would change the outcome. Export with
`./ctf export cedar-log.md`. Submit any assigned working files separately.

## 11 · Some Assembly Required

After Lecture 17 · Repair in C · `./ctf open 11` · `./ctf evidence 11`

The operator remembers one recount request. A printout from the receiver
shows five chunks from two connections. How many commands did the station
actually receive? Write what each client has pending after each row before
you look at the code.

Edit `work/stream.c`. A test driver calls `feed` once per chunk, passing a
pointer to that client's state. `length` counts bytes. You may read only
those bytes. A chunk can end anywhere, including in the middle of a word.
The station protocol uses ASCII with no embedded NULs. The byte `\n`
terminates a command.

- Each stream starts zeroed. Keep one unfinished line per client. Pass
  each complete line to `emit(client, line)` as a NUL-terminated C string,
  without the newline. The helper copies it immediately. Empty lines count.
- Handle **every** complete line in a chunk. Retain any leftover prefix.
  A client sending `"IN"` followed by `"FO\nGO\nP"` produces `INFO` and
  `GO`, with `P` still pending.
- `LIMIT` is 16 payload bytes. An exactly full line is valid. On the
  seventeenth byte, discard that entire line through its newline. No
  truncated prefix or suffix should reach `emit`. Continue with the next
  line, even if it arrives in the same chunk. See `repairs/stream.h`.
- `disconnect` drops all pending state for that client. Its slot may be
  reused. Do not flush a partial line when the client goes away.

**Check** · `./ctf check 11`

**Explain** · Draw the two buffers through the receive trace. How many
complete recount commands are present? What evidence would you need to
show that a complete command was also accepted by the application?

## 12 · The Last Message

After Lecture 15 · Repair in C · `./ctf open 12` · `./ctf evidence 12`

The restart supervisor has the right shipment number and the probe has
already exited. The supervisor still won't certify the report. Try
`./ctf check 12` and sketch the pipe ends owned by the three processes.

Edit `work/recovery.c`. The driver makes a real pipe and forks a probe and
an auditor. Each setup function runs in its own process. The relay needs
only the read end. The probe needs only the write end until the driver
finishes its report. The auditor uses a separate control channel and needs
no report descriptors after setup. Preserve these roles.

`dup(fd)` creates another descriptor referring to the same open file
description. Closing either descriptor leaves the other valid. Use
`close` on the unused report descriptors in the appropriate setup function.
The numbers can change between runs. The argument names are stable.

For this exercise, the driver checks whether a read would block, then
releases the auditor so you can try again. In the incident, the auditor
had to wait for the relay's status. Both the report and a real EOF must
arrive before that status can be sent.

**Check** · `./ctf check 12`

**Explain** · Identify the last writer in each trial, including its
descriptor number. Why does reading the complete report still leave
the relay waiting? Explain why waiting for the auditor to exit first
would fail.

## 13 · The Missing Shipment

After Lecture 11 · Log investigation · `./ctf evidence 13`

The dashboard counts an inspection each time a worker finishes a bin.
The clerk needs every bin inspected exactly once. Decide whether the green
total proves that happened.

Use the log in `outage/claims.txt`. Make a tally for each numbered bin.
A range such as 02–04 covers three bins. A CLAIM records an intention.
Only DONE establishes completion. Keep repeated completions in the total.

Submit four decimal numbers in order. Give the total number of individual
bin inspections, the number of distinct bins inspected, the **lowest bin
number** inspected more than once and the lowest bin number never inspected.

**Check** · `./ctf check 13 total distinct first_repeat first_gap`

**Explain** · Cite the two crews and completion ticks for the conflicting
range. Sketch a post-join test that would catch this failure in Assignment 3.
Can this log by itself establish which source line caused the bad claims?

## 14 · Everybody Is Waiting

After Lecture 12 · Snapshot investigation · `./ctf evidence 14`

At the north depot the packer assembles a shipment summary. The recorder
updates the ledger. During a recount both paths need the queue and the
ledger. The heartbeat advances when a summary is published. The sampler
runs independently of both workers.

Read `outage/waits.txt`. Each pair of rows describes one instant. Draw an
arrow from a blocked worker to the worker who must release its requested
mutex. A condition waiter releases the associated mutex while sleeping.
A running worker can finish its current operation. Locks never expire.

Find the **first** sample proving that neither worker can make progress.
Submit the sample letter, the mutex the packer **needs**, the mutex the
recorder **needs**, and the heartbeat count at that instant. Use Q and L
for the mutexes.

**Check** · `./ctf check 14 sample packer_needs recorder_needs heartbeat`

**Explain** · Draw the cycle. Identify a possible next action in each
earlier sample. Propose a single lock order both paths can follow and
explain which edge of your cycle it prevents.

## 15 · The Ghost Writer

After Lecture 16 · Process experiment · `./ctf evidence 15`

The alarm printer seems to have logged the same event twice. Compare the
two captures in `outage/alarm.txt` with the number of alarm-printing calls
in `outage/ghost.c`. Predict what happens to bytes still in the C library's
output buffer when the process forks. The child and parent both return
normally from main.

Run these **at the shell**, one at a time.

```sh
./outage/ghost
./outage/ghost | cat
./outage/ghost line
./outage/ghost full
./outage/ghost flush
```

The first pair uses your environment's default buffering. The last three
select line buffering, full buffering, and full buffering with a deliberate
`fflush(stdout)` before the fork. Use those three modes for the check even
when your terminal captures output. This is an observation of the course
Linux/glibc environment. In production, flush pending output before a fork
when both processes will use the stream.

For the last field, predict a variation. Imagine **both** processes fork
once more before either prints anything else. All forks succeed. Each
resulting process exits normally with its own copy of the original
unflushed full buffer. How many copies of the alarm line reach the log?

**Check** · `./ctf check 15 line full flush twice`

**Explain** · Label the pending bytes in the parent and child, then account
for the extra fork. How many separate alarms does this transcript establish?

## 16 · The Fastest Route

After Lecture 13 · Cache investigation · `./ctf evidence 16`

Someone blamed the outage on a change to scan order. Use the tiny cache
described in `outage/scan.txt` to separate a plausible performance problem
from evidence of a permanent stop.

Draw four empty slots numbered 0–3. A block holds two consecutive integers.
For integer index i, the block number is i divided by two, rounded down.
Block b can use only set b modulo four. If that set already contains b,
count a hit. Otherwise count a miss and install b. Replacing a different
resident block is an eviction. Filling an empty set is a cold miss.

For example, in the sequence 2, 3, 10, the first two references share block
1 in set 1. The third asks for block 5 in that same set and evicts block 1.
Now work each supplied trace from an empty cache. Submit three miss counts,
then the **integer index being accessed** when the column trace first
evicts a resident block.

**Check** · `./ctf check 16 rows columns tiles first_eviction`

**Experiment** · Run `./outage/route` at the shell. The larger grid in
`outage/route.c` uses two loop orders and alternates which runs first.
Compare the checksums before comparing the timings. The flag depends
only on the small model. Your hardware, compiler and other users can
all affect the measurements.

**Explain** · Trace the first four column accesses. Explain how the tiled
order can exploit locality. What does the scan completion time tell you
about the outage?

## 17 · Return to Sender

After Lecture 17 · Repair in C · `./ctf open 17` · `./ctf evidence 17`

The watchdog runs independently of the publishing workers. The desk got
a valid report header and no reason for the alarm. Trace the first attempt
from `outage/alert.txt`. What should the next request have been?

Edit `work/transmit.c`. The lab's `station_send(pointer, count)` simulates a
blocking transport. Its first argument must point at the next unsent byte.
Request the whole remaining suffix each time. The block can contain zeros.
Use the supplied length. Use `ssize_t` for the helper result so a negative
return stays negative.

| Result | Required behavior |
|---|---|
| Positive | That many bytes were accepted. Advance exactly that far. |
| -1 and errno equals EINTR | The call was interrupted. Retry the same suffix. |
| -1 for any other reason | Stop and return -1. |
| 0 with data left | Stop and return -1. Do not spin. |

Return 0 after all bytes have been accepted. A zero-length block needs
no call. The harness supplies short transfers, interruptions, a vanished
peer and a zero-progress case. The helper never requires a real socket.

**Check** · `./ctf check 17`

**Explain** · Give the next offset and remaining count after the first
short send. Trace the interrupted case too. Could a perfect send loop
have prevented the initial loss of publication?

## 18 · Borrowed Time

After Lecture 21 · Repair in Rust · `./ctf open 18` · `./ctf evidence 18`

The post-incident desk is porting its labels to Rust. A recovery tag has
to survive reuse of the scratch string. Run `./ctf check 18` for the
compiler's first report. Work through `work/dispatch.rs` one function
at a time. Use Rust 2021 or later. No Cargo packages are needed.

1. `archive` takes ownership of a String. Return that String and its original
   length **in bytes**. Use the original allocation. Which line moves it?
2. `stamp` takes a mutable reference. Append exactly one space followed
   by OK. Return the byte count **before** the change. A slice into the
   old contents cannot remain in use across an operation that could move
   the storage.
3. `tag` borrows a route. Return an independently owned String containing
   `Cedar/` followed by the route. Update the declared return type as well
   as the expression. The driver drops its input before using the tag.

Keep all three functions public. Use safe Rust. Avoid cloning to work
around a move. See the example record for the exact formatting.

**Check** · `./ctf check 18`

**Explain** · Describe the three lifetime problems. Compare the final
tag's owner with the caller of the earlier C label routine. Which of the
night's symptoms could a compiler error in this later port have caused?
