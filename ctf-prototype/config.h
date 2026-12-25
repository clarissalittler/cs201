/* Optional term overrides. Rebuild with make clean && make after changing them. */
#if __has_include("local_config.h")
#include "local_config.h"
#endif

#ifndef STATION
#define STATION "Cedar"
#endif
#ifndef STATUS_WORD
#define STATUS_WORD 0x32d
#endif
#ifndef GATE_BYTE
#define GATE_BYTE 0xc7
#endif
#ifndef RECORD_INDEX
#define RECORD_INDEX 2
#endif
#ifndef DEPTH
#define DEPTH 5
#endif

#if STATUS_WORD < 256 || STATUS_WORD > 65535
#error "STATUS_WORD must fit in two bytes and require both"
#endif
#if GATE_BYTE < 0xb0 || GATE_BYTE >= 0xf0
#error "GATE_BYTE must be in 0xb0..0xef"
#endif
#if RECORD_INDEX < 0 || RECORD_INDEX > 3
#error "RECORD_INDEX must be in 0..3"
#endif
#if DEPTH < 3 || DEPTH > 12
#error "DEPTH must be in 3..12"
#endif
