/* Exercise the loader adapter with a fake engine store, using the audited PEX
 * as input. The output can be inspected independently with SkQE. */
#include <assert.h>
#include <stdio.h>

#include "../tools/native/cooldown_loader.c"

typedef struct {
    Store base;
    uint8_t bytes[ETR_STOCK_SIZE];
    bool open;
    unsigned opens, closes;
} Stock;

static unsigned passthrough, patched;
static bool accept_patch = true;
static FILE *output;

static size_t stock_size(const Store *store)
{
    (void)store;
    return ETR_STOCK_SIZE;
}

static int stock_read(Store *store, size_t size, void *data)
{
    const Stock *stock = (const Stock *)store;
    assert(stock->open);
    assert(size == sizeof(stock->bytes));
    memcpy(data, stock->bytes, size);
    return store_ok;
}

static bool stock_open(Store *store, const char *name)
{
    Stock *stock = (Stock *)store;
    assert(_stricmp(name, "_00e_game_talentcooldownsc") == 0);
    assert(!stock->open);
    stock->open = true;
    ++stock->opens;
    return true;
}

static void stock_close(Store *store)
{
    Stock *stock = (Stock *)store;
    assert(stock->open);
    stock->open = false;
    ++stock->closes;
}

static const void *stock_path(Store *store)
{
    return store;
}

static bool stock_is_open(const Store *store)
{
    return ((const Stock *)store)->open;
}

static const StoreMethods stock_methods = {
    .size = stock_size, .read = stock_read, .open = stock_open, .close = stock_close,
    .path = stock_path, .is_open = stock_is_open
};

static bool fake_parser(Loader *loader, const char *name, void *object)
{
    Store *store = loader->store;
    if (store->methods != &memory_methods) {
        ++passthrough;
        assert(!stock_is_open(store));
        return true;
    }
    ++patched;
    assert(loader->error_logger == object);
    assert(loader->parser_flags == 1 && loader->string_table[0] == 0);
    const Store *original = store->methods->path(store);
    assert(original && stock_is_open(original));
    assert(store->methods->open(store, name));
    assert(store->methods->is_open(store) && store->methods->is_good(store));
    assert(store->methods->size(store) == ETR_PATCHED_SIZE);
    uint8_t bytes[ETR_PATCHED_SIZE];
    assert(store->methods->read(store, sizeof(bytes), bytes) == store_ok);
    assert(store->methods->at_end(store));
    assert(store->methods->read(store, 1, bytes) != store_ok);
    assert(store->methods->seek(store, (uint32_t)-2, 1) == store_ok);
    assert(store->methods->position(store) == sizeof(bytes) - 2);
    assert(store->methods->seek(store, (uint32_t)-1, 0) != store_ok);
    assert(has_digest(bytes, sizeof(bytes), patched_digest));
    if (accept_patch)
        assert(fwrite(bytes, 1, sizeof(bytes), output) == sizeof(bytes));
    store->methods->close(store);
    assert(!store->methods->is_open(store));
    return accept_patch;
}

int main(int argc, char **argv)
{
    assert(argc == 3);
    FILE *input = fopen(argv[1], "rb");
    assert(input);
    Stock stock = { .base.methods = &stock_methods };
    assert(fread(stock.bytes, 1, sizeof(stock.bytes), input) == sizeof(stock.bytes));
    assert(fgetc(input) == EOF);
    fclose(input);

    original_load = fake_parser;
    expected_store = &stock_methods;
    Loader loader = { .store = &stock.base, .parser_flags = 1, .error_logger = &stock };
    const char *target = "_00E_Game_TalentCooldownSC";
    output = fopen(argv[2], "wb");
    assert(output);
    assert(load_class(&loader, "Quest", &stock));
    assert(passthrough == 1 && patched == 0 && stock.opens == 0);
    assert(load_class(&loader, target, &stock));
    assert(passthrough == 1 && patched == 1 && stock.opens == 1 && stock.closes == 1);
    assert(loader.store == &stock.base && loader.parser_flags == 1);
    fclose(output);

    accept_patch = false;
    assert(load_class(&loader, target, &stock));
    assert(passthrough == 2 && patched == 2 && stock.opens == 2 && stock.closes == 2);
    stock.bytes[0] ^= 1;
    assert(load_class(&loader, target, &stock));
    assert(passthrough == 3 && patched == 2 && stock.opens == 3 && stock.closes == 3);
    assert(!SKSEPlugin_Load(&(SKSEInterfacePrefix){ .runtime_version = runtime_1_7_104 + 16 }));
    assert(!SKSEPlugin_Load(&(SKSEInterfacePrefix){ .runtime_version = runtime_1_7_104 }));
    puts("Native loader passed stock, unrelated script, parser rejection, hash mismatch, and runtime mismatch checks.");
    return 0;
}
