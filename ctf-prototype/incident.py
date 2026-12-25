"""Evidence and observation checks for shipment 41. All times are station time."""
from collections import Counter
from pathlib import Path
from textwrap import fill
import zlib

from check import output

ROOT = Path(__file__).resolve().parent
# In incident order, independent of the order in which the class plays.
TIMELINE = {
    16: ("03:16:38", "scan", "The slow scan finished before the freeze. Timing alone cannot explain the lost heartbeat."),
    13: ("03:16:48", "claims", "The green dashboard counted work, including repeats. An inspection gap prompted a recount."),
    11: ("03:16:58", "wire", "The two streams carry one complete RECOUNT 41 command. A receipt confirms the queue accepted it at 03:16:59."),
    14: ("03:17:00", "waits", "The recount and publication paths each held a mutex needed by the other. Neither could publish the next heartbeat."),
    15: ("03:17:02", "alarm", "A single alarm was still buffered at fork. Two redirected copies appeared in the archive."),
    17: ("03:17:04", "alert", "The watchdog stopped after a short send. The desk never received the reason field."),
    12: ("03:17:08", "relay", "An inherited write descriptor kept the report pipe open and stalled automatic recovery."),
    18: ("03:22:00", "labels", "After manual recovery, the archive can now own its tags independently of the desk's input."),
}
FIELDS = {
    13: ("total distinct first_repeat first_gap", (
        "Sum the sizes of all DONE ranges. Include both endpoints and count repeats.",
        "How many bins have at least one DONE mark? Count each such bin once.",
        "Scan from bin zero for the first tally above one. Give the bin number.",
        "Look for the lowest bin with no DONE marks. A CLAIM can be cancelled.")),
    14: ("sample packer_needs recorder_needs heartbeat", (
        "Draw fresh arrows for each sample. Where do they first form a cycle?",
        "Which mutex is the packer waiting to acquire? Check the state column.",
        "Follow the recorder's request to the mutex the other worker owns.",
        "Read the publication count on the same row as the first cycle.")),
    15: ("line full flush twice", (
        "Run ./outage/ghost line at the shell. Count only ALARM lines.",
        "Use ./outage/ghost full. What remains in memory when fork runs?",
        "Use ./outage/ghost flush. What did fflush send before fork?",
        "Start with full buffering. Draw one more fork for each process before flushing.")),
    16: ("rows columns tiles first_eviction", (
        "Start empty. Which adjacent indices in rows share a block?",
        "Clear all four sets. Track which block occupies each set as you read columns.",
        "Keep the cache across tile boundaries. Which blocks can you reuse?",
        "Give the array index in columns that first displaces a block from an occupied set.")),
}
VERDICT = (13, 14, 12, 15)
ROLES = ("recount trigger", "publication freeze", "blocked restart", "duplicate alarm")
BRIEF = ("At 03:17 the north depot stopped publishing updates for shipment 41. "
         "The inspection count looked perfect. The alarm appeared twice. "
         "Why was a manual restart needed five minutes later? Recover the eight records in any order.")
CLOSURE = ("The clerk requested a recount after a gap in bin coverage. The recount "
           "and publication paths then took the same locks in opposite orders. "
           "The restart relay stalled separately while a writer remained open. "
           "Two copies of a buffered alarm made one incident look like two.")


def evidence(level):
    return (ROOT / "outage" / (TIMELINE[level][1] + ".txt")).read_text(encoding="utf-8")


def inspections():
    visits = Counter()
    for line in evidence(13).splitlines():
        fields = line.split()
        if len(fields) == 4 and fields[2] == "DONE":
            lo, hi = map(int, fields[3].split("-"))
            visits.update(range(lo, hi + 1))
    return (sum(visits.values()), len(visits), min(i for i in visits if visits[i] > 1),
            min(i for i in range(24) if visits[i] == 0))


def first_cycle():
    waiting = {}
    for line in evidence(14).splitlines():
        fields = line.split()
        if fields[5:7] != ["waiting", "for"]:
            continue
        sample, _, beat, worker, held, _, _, wanted = fields
        pair = waiting.setdefault(sample, {})
        pair[worker] = (held, wanted)
        if "packer" in pair and "recorder" in pair and pair["packer"] == pair["recorder"][::-1]:
            return sample, pair["packer"][1], pair["recorder"][1], int(beat)
    raise RuntimeError("No complete wait cycle in the station log.")


def alarms():
    return tuple(output("./outage/ghost", mode).count("ALARM 41")
                 for mode in ("line", "full", "flush")) + (2 ** 2,)


def cache():
    misses = []
    first = None
    for line in evidence(16).splitlines():
        fields = line.split()
        if not fields or fields[0] not in ("rows", "columns", "tiles"):
            continue
        slots = [None] * 4
        count = 0
        for index in map(int, fields[1:]):
            block = index // 2
            slot = block % 4
            if slots[slot] != block:
                if fields[0] == "columns" and first is None and slots[slot] is not None:
                    first = index
                count += 1
                slots[slot] = block
        misses.append(count)
    return (*misses, first)


def observe(level, args):
    fields, hints = FIELDS[level]
    if len(args) != len(fields.split()):
        raise ValueError(f"Usage: check {level} {fields}")
    expected = {13: inspections, 14: first_cycle, 15: alarms, 16: cache}[level]()
    if len(expected) != len(args) or len(hints) != len(args):
        raise RuntimeError("The station record is incomplete. Check your copy of outage/.")
    for field, actual, value, hint in zip(fields.split(), args, expected, hints):
        if isinstance(value, int):
            try:
                actual = int(actual, 10)
            except ValueError:
                raise ValueError(f"Enter {field} in decimal.") from None
        else:
            actual = actual.upper()
        if actual != value:
            print(f"Recheck {field}. {hint}")
            return None
    token = zlib.crc32(" ".join(map(str, expected)).encode())
    return f"CS201{{outage_{TIMELINE[level][1]}_{token:08x}}}"


def timeline(recovered, confirmed):
    lines = ["The Great Cedar Station Outage", "", fill(BRIEF, 74), ""]
    for level, (time, name, fact) in TIMELINE.items():
        text = fact if level in recovered else f"{name}  ·  open {level}"
        lines.append(fill(f"{time}  {level}  {text}", 76, subsequent_indent=" " * 14))
    lines.extend(["", f"{len(recovered)}/8 records recovered."])
    if confirmed:
        lines.extend(["", "Incident reconstruction", fill(CLOSURE, 74)])
        if len(recovered) == 8:
            lines.extend(["", "03:22:01  NORTH DEPOT ONLINE   /   shipment 41",
                          'Jo: "The board just changed. I sent someone to check those',
                          'three bins by hand. This time, give me the bin numbers."',
                          "", "Final shift note: Which change would prevent the freeze,",
                          "and which would only improve our diagnosis?"])
    else:
        lines.extend(["", "Use evidence N for the record and guide N for the task.",
                      "Suggested course order  13 14 16 12 15 17 11 18",
                      "For the verdict, give four recovered level numbers in this order.",
                      "verdict TRIGGER FREEZE RESTART ECHO",
                      "What prompted a recount? What froze publication?",
                      "What blocked recovery? Why did the alarm print twice?"])
    return "\n".join(lines)
