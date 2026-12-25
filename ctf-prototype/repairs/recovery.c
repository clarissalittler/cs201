#include <unistd.h>

/* Called after fork. The relay reads the report to EOF. The probe writes it.
   The auditor inherited a second name for the report output during startup.
   It must stay alive to record the relay's final status on a separate channel.
   Close only unused report descriptors. Keep all three roles running. */

void setup_relay(int input, int output) {
    (void)input;
    close(output);
}

void setup_probe(int input, int output) {
    close(input);
    (void)output;
}

void setup_auditor(int input, int output, int mirror) {
    close(input);
    close(output);
    (void)mirror;
}
