struct label {
    char *name;
};

struct label *make_label(const char *name);
void drop_label(struct label *item);
