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
clues. In an investigation, replace the names after `check N` with
your answers in order. In a repair, `open N` creates your file in `work/`.
Run `check N` once **before** editing. Keep the first failing example,
change your working copy and run the same check again. The original
files stay in `repairs/`. Use `note N TEXT` to record your reasoning.

Each successful check adds a finding to `outage`. You can solve the
records in any order. For a course-length playthrough, try 13, 14, 16,
12, 15, 17, 11 and 18 in lecture order. Try the short-send loop in 17
before juggling two clients in 11. For a mystery night, start at
the frozen board in 14 and work outward. No live network connection
or running station service is needed. Level 18 alone requires Rust.

The [worksheet](WORKSHEET.md) has blank traces for all eight records.
At the `cedar>` prompt use `guide N` to see the rules for a record.
Run commands starting with `./outage/` in a second shell in the same
directory, or type `quit` first. The console remembers your progress.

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

Lecture 17's echo server could send back whatever it just read. Here the
station must wait for a whole command. The driver replays saved chunks
without a socket, one call to `feed` per row. It passes a pointer to
that client's state. `length` counts bytes. You may read only
those bytes. A chunk can end anywhere, including in the middle of a word.
There is no guarantee of a terminator at the end of the chunk. The
station uses ASCII with no embedded NULs. The byte `\n` ends a command.

Read the three fields in `repairs/stream.h`. Each stream starts zeroed.
`client->used` counts payload bytes in this client's `pending` array.
Its extra slot is for the C string terminator `\0`. In the test output,
`A[]` means A emitted an empty command. Silence means no call to `emit`.

Edit `work/stream.c` in three passes. The check stops after the first
group with failures. Rerun it after each change.

1. **Lines.** Try `"IN"` followed by `"FO\nGO\nP"`. The first call should
   be silent. The next should emit `INFO` and `GO`, with `P` still pending.
   Pass every complete line, even an empty one, to `emit(client, line)`
   as a NUL-terminated string without the newline. It copies immediately.
2. **Clients.** Follow one column of your trace while the other client
   sends. What must survive between calls? On `disconnect` forget the
   departing client's partial line without emitting it. Its slot can be reused.
3. **Limits.** Imagine a limit of three. After `ABC`, a newline would
   finish a valid command. A fourth payload byte spoils the whole line.
   If the next chunk is `"Dmore\nOK\n"`, only `OK` should reach the station.
   The real `LIMIT` is 16. The last field, `discard`, is a boolean
   (`true` or `false`). Use it to remember a spoiled line across chunks
   until its newline. What if the client disconnects before then?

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

Recall the two processes in Lecture 15's `fdPipe.c`. Each child gets
its own copy of the relay's descriptor table. Cross out a descriptor
only in the process that closes it. In C, `(void)input;` just tells
the compiler the parameter is deliberately unused. It leaves it open.

One extra operation matters here. If `dup(7)` returns 9, then 7 and 9
refer to the same pipe end in that process. Closing 7 leaves 9 valid.
Add the duplicate to your sketch, then follow each `close`. An empty
pipe with a writer still open makes a blocking read wait. With every
writer closed, a read of that empty pipe returns zero (EOF).

Use the parameter names in your repair. The driver reserves an extra
descriptor in the second trial, so the numbers change. Save both
original traces before editing. Which process still has a way to write?

You can ignore `poll` and `socketpair` in the driver. They let it
check whether a read would block and then release the auditor so you
can try again. In the incident, the auditor had to wait for the relay's
status. Both the report and a real EOF must arrive before that status
can be sent.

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

Try a smaller manifest first. For bins 0–3, suppose DONE covers 0–1
and then 1–2. Your tallies would be `1 2 1 0`. Their sum is four, but
only three bins have a mark. For the real log use the same method.
Read "first" in the check as lowest bin number, regardless of tick.

Submit four decimal numbers in order. Give the total number of individual
bin inspections, the number of distinct bins inspected, the **lowest bin
number** inspected more than once and the lowest bin number never inspected.

**Check** · `./ctf check 13 total distinct first_repeat first_gap`

**Explain** · Cite the two crews and completion ticks for the conflicting
range. In Assignment 3 each array element starts at zero and should be
incremented once. What would you check after joining all the workers?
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

Try reading one row aloud. If Ada holds X and waits for Y, which Ben
holds, draw Ada → Ben and label the arrow Y. Can Ben finish and let go?
Start a fresh drawing for each sample. As in Lecture 12's dining
philosophers, you need a reason why progress is impossible. Two identical
heartbeat readings alone could just mean a slow worker.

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

In the code, `setvbuf` just selects the buffering rule. A newline sends
the line in line mode. In full mode this short message fits in memory
until a flush or normal exit. Draw a box for pending bytes just before
`fork`. As in Lecture 8, the child continues with a return value of zero.
The parent's `waitpid` puts its final message after the child's exit.
Count only lines containing ALARM. What changes between full and flush
if you leave the alarm call itself alone?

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

Lecture 13 used two sets. Here draw **four** empty slots numbered 0–3.
A block still holds two consecutive integers.
For integer index i, the block number is i divided by two, rounded down.
Block b can use only set b modulo four. If that set already contains b,
count a hit. Otherwise count a miss and install b. Replacing a different
resident block is an eviction. Filling an empty set is a miss too.

For example, in the sequence 2, 3, 10, the first two references share block
1 in set 1. The third asks for block 5 in that same set and evicts block 1.
For this little example you would record two misses and index 10 for
the eviction, even though it was the third access and used set 1.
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

Recall `writeAll` in Lecture 15's `fdCat.c`. Try a six-byte report on
paper. If the first call accepts two, the next request starts at byte
offset 2 and asks for four. With an `unsigned char *`, adding one to
the pointer advances one byte. Before each call, bytes accepted plus
bytes remaining should equal the original length.

First get the short report through. Then use the rehearsal in the
evidence to trace the interruptions. For each call follow these rules.

- A positive result counts bytes accepted. Advance exactly that far.
- Only inspect `errno` when the result is -1. If `errno == EINTR`, the
  call was interrupted before sending bytes. Retry the same suffix.
- Any other error (including `EPIPE`, the peer going away) means return -1.
- Zero with bytes left means return -1. Retrying could loop forever.

Return 0 after all bytes have been accepted. A zero-length block needs
no call. The driver may stop at a bad request. Fix that call and rerun.
The simulated helper handles the transport, so no socket setup or
signal handling is required.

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

Look for the lines marked in `dispatch.rs`. Read the first error and
its notes, make one change and check again. Seeing the next error move
to another function is progress. Once the file compiles, the driver
checks the returned types and values.

Bring three ideas from Lecture 21's move, borrow and slice examples.

- A `String` owns its bytes. `as_str()` lends a view (`&str`).
  Passing `&mut String` lets the function change a string the caller owns.
- `len()` gives a byte count, a `usize` you can copy. For example,
  `"Δ".len()` is 2 in UTF-8. `push_str` appends text and may move the bytes.
- `format!` makes a fresh `String`. The type after `->` must match the
  value returned by the final expression, written without a semicolon.

Use those ideas to meet the desk's three requirements.

1. `archive` takes ownership of a String. Return that String and its original
   length **in bytes**. Use the original allocation. Which line moves it?
2. `stamp` takes a mutable reference. Append exactly one space followed
   by OK. Return the byte count **before** the change. A slice into the
   old contents cannot remain in use across an operation that could move
   the storage.
3. `tag` borrows a route. Return an independently owned String containing
   `Cedar/` followed by the route. Update the declared return type as well
   as the expression. The driver drops its input before using the tag.

Keep all three functions public. Use safe Rust. If the compiler suggests
`clone()`, remember that it creates a separate allocation. Solve the move
without a clone. See the example record for the exact formatting.

**Check** · `./ctf check 18`

**Explain** · For each repair, mark the move or the last use of a borrow.
Who owns the returned tag? Compare with a C function returning a pointer
to a local array. Could this port have caused any of the night's symptoms?
