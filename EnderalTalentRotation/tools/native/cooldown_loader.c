/* Steam Enderal SE 2.1.4.4 / Skyrim 1.7.104.0, x64. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <bcrypt.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

#include "bridge_data.h"

enum {
    runtime_1_7_104 = 0x01070680,
    loader_vtable_rva = 0x1b25d38,
    store_vtable_rva = 0x198cf18,
    load_class_rva = 0x14a42c0,
    load_class_slot = 3,
    store_ok = 0,
    store_error = 1,
    store_read_only = 2
};

typedef struct Store Store;
typedef struct {
    void (*destroy)(Store *, unsigned int);
    size_t (*size)(const Store *);
    size_t (*position)(const Store *);
    int (*seek)(Store *, size_t, int);
    int (*read)(Store *, size_t, void *);
    int (*write)(Store *, size_t, const void *);
    bool (*open)(Store *, const char *);
    void (*close)(Store *);
    const void *(*path)(Store *);
    bool (*is_open)(const Store *);
    bool (*is_good)(const Store *);
    bool (*at_end)(const Store *);
} StoreMethods;

/* The stock PEX parser reads and writes the byte-swap flag directly. */
struct Store {
    const StoreMethods *methods;
    uint32_t ref_count;
    uint8_t swap_bytes;
    uint8_t reserved[19];
};

typedef struct {
    Store base;
    uint8_t data[ETR_PATCHED_SIZE];
    const void *path;
    size_t position;
    bool open;
} MemoryStore;

/* GetClass constructs and clears its own temporary string table. Give the
 * target call a separate loader view so the original store is never swapped
 * out from under another loader operation. */
typedef struct {
    void *vtable;
    void *error_logger;
    Store *store;
    uint8_t string_table[24];
    uint8_t major;
    uint8_t minor;
    uint8_t parser_flags;
    uint8_t reserved[5];
} Loader;

_Static_assert(sizeof(Store) == 0x20 && offsetof(Store, swap_bytes) == 0x0c, "Script store ABI");
_Static_assert(sizeof(Loader) == 0x38 && offsetof(Loader, parser_flags) == 0x32, "Script loader ABI");

typedef bool (*LoadClass)(Loader *, const char *, void *);
static LoadClass original_load;
static const StoreMethods *expected_store;

static bool has_digest(const uint8_t *data, size_t size, const uint8_t expected[32])
{
    BCRYPT_ALG_HANDLE algorithm;
    uint8_t digest[32];
    if (BCryptOpenAlgorithmProvider(&algorithm, BCRYPT_SHA256_ALGORITHM, NULL, 0) < 0)
        return false;
    NTSTATUS result = BCryptHash(algorithm, NULL, 0, (uint8_t *)data, (ULONG)size, digest, sizeof(digest));
    BCryptCloseAlgorithmProvider(algorithm, 0);
    return result >= 0 && memcmp(digest, expected, sizeof(digest)) == 0;
}

static void memory_destroy(Store *store, unsigned int flags)
{
    /* The owner is the calling stack. GetClass only closes the store. */
    (void)store;
    (void)flags;
}

static size_t memory_size(const Store *store)
{
    return ((const MemoryStore *)store)->open ? ETR_PATCHED_SIZE : 0;
}

static size_t memory_position(const Store *store)
{
    return ((const MemoryStore *)store)->position;
}

static int memory_seek(Store *store, size_t offset, int mode)
{
    MemoryStore *memory = (MemoryStore *)store;
    int64_t origin;
    switch (mode) {
        case 0: origin = 0; break;
        case 1: origin = (int64_t)memory->position; break;
        case 2: origin = ETR_PATCHED_SIZE; break;
        default: return store_error;
    }
    /* The 1.7.104 store sign-extends EDX before forwarding seek offsets. */
    int64_t delta = (int32_t)offset;
    if (!memory->open || delta < -origin || delta > ETR_PATCHED_SIZE - origin)
        return store_error;
    memory->position = (size_t)(origin + delta);
    return store_ok;
}

static int memory_read(Store *store, size_t size, void *output)
{
    MemoryStore *memory = (MemoryStore *)store;
    if (!memory->open || size > ETR_PATCHED_SIZE - memory->position)
        return store_error;
    if (size != 0)
        memcpy(output, memory->data + memory->position, size);
    memory->position += size;
    return store_ok;
}

static int memory_write(Store *store, size_t size, const void *data)
{
    (void)store;
    (void)size;
    (void)data;
    return store_read_only;
}

static bool memory_open(Store *store, const char *name)
{
    (void)name;
    MemoryStore *memory = (MemoryStore *)store;
    memory->position = 0;
    memory->open = true;
    store->swap_bytes = 0;
    return true;
}

static void memory_close(Store *store)
{
    ((MemoryStore *)store)->open = false;
}

static const void *memory_path(Store *store)
{
    return ((MemoryStore *)store)->path;
}

static bool memory_is_open(const Store *store)
{
    return ((const MemoryStore *)store)->open;
}

static bool memory_at_end(const Store *store)
{
    return memory_position(store) >= ETR_PATCHED_SIZE;
}

static const StoreMethods memory_methods = {
    memory_destroy, memory_size, memory_position, memory_seek, memory_read, memory_write,
    memory_open, memory_close, memory_path, memory_is_open, memory_is_open, memory_at_end
};

static bool apply_bridge(MemoryStore *output, const uint8_t stock[ETR_STOCK_SIZE])
{
    if (!has_digest(stock, ETR_STOCK_SIZE, stock_digest))
        return false;
    size_t cursor = 0, position = 0;
    for (size_t i = 0; i < sizeof(bridge_edits) / sizeof(bridge_edits[0]); ++i) {
        const BridgeEdit *edit = &bridge_edits[i];
        size_t unchanged = edit->offset - cursor;
        memcpy(output->data + position, stock + cursor, unchanged);
        position += unchanged;
        memcpy(output->data + position, edit->bytes, edit->size);
        position += edit->size;
        cursor = edit->offset + edit->remove;
    }
    memcpy(output->data + position, stock + cursor, ETR_STOCK_SIZE - cursor);
    return has_digest(output->data, ETR_PATCHED_SIZE, patched_digest);
}

static bool load_class(Loader *loader, const char *name, void *object)
{
    if (!name || _stricmp(name, "_00e_game_talentcooldownsc") != 0)
        return original_load(loader, name, object);

    Store *stock = loader->store;
    if (!stock || stock->methods != expected_store || stock->methods->is_open(stock) ||
        !stock->methods->open(stock, name))
        return original_load(loader, name, object);

    uint8_t original[ETR_STOCK_SIZE];
    MemoryStore memory = { .base.methods = &memory_methods };
    bool ready = stock->methods->size(stock) == sizeof(original) &&
                 stock->methods->read(stock, sizeof(original), original) == store_ok &&
                 apply_bridge(&memory, original);
    if (ready) {
        /* Keep the winning resource open while GetClass uses its interned path
         * for diagnostics. All PEX bytes come from the in-memory store. */
        memory.path = stock->methods->path(stock);
        Loader view = { .vtable = loader->vtable, .error_logger = loader->error_logger,
                        .store = &memory.base, .parser_flags = loader->parser_flags };
        bool loaded = original_load(&view, name, object);
        stock->methods->close(stock);
        if (loaded)
            return true;
    } else {
        stock->methods->close(stock);
    }
    return original_load(loader, name, object);
}

typedef struct {
    uint32_t skse_version;
    uint32_t runtime_version;
    uint32_t editor_version;
    uint32_t is_editor;
} SKSEInterfacePrefix;

/* Layout from SKSE's public PluginAPI.h. Exact runtime compatibility since
 * this adapter uses only the audited version's loader and store ABI. */
typedef struct {
    uint32_t data_version, plugin_version;
    char name[256], author[256], support_email[252];
    uint32_t independence_ex, independence, runtimes[16], required_skse;
} PluginVersion;

_Static_assert(sizeof(PluginVersion) == 0x350, "SKSE version data ABI");

__declspec(dllexport) PluginVersion SKSEPlugin_Version = {
    .data_version = 1, .plugin_version = 1, .name = "Enderal Talent Rotation",
    .runtimes = { runtime_1_7_104 }
};

__declspec(dllexport) bool SKSEPlugin_Load(const SKSEInterfacePrefix *skse)
{
    if (!skse || skse->is_editor || skse->runtime_version != runtime_1_7_104)
        return false;

    uint8_t *module = (uint8_t *)GetModuleHandleW(NULL);
    if (!module)
        return false;
    const IMAGE_DOS_HEADER *dos = (const IMAGE_DOS_HEADER *)module;
    if (dos->e_magic != IMAGE_DOS_SIGNATURE)
        return false;
    const IMAGE_NT_HEADERS64 *nt = (const IMAGE_NT_HEADERS64 *)(module + dos->e_lfanew);
    if (nt->Signature != IMAGE_NT_SIGNATURE || nt->OptionalHeader.SizeOfImage != ETR_EXE_IMAGE_SIZE ||
        nt->FileHeader.TimeDateStamp != ETR_EXE_TIMESTAMP)
        return false;

    void *volatile *slot = (void *volatile *)(module + loader_vtable_rva) + load_class_slot;
    void *target = module + load_class_rva;
    if (*slot != target || !has_digest(target, ETR_LOADER_PREFIX_SIZE, loader_digest))
        return false;

    original_load = (LoadClass)target;
    expected_store = (const StoreMethods *)(module + store_vtable_rva);
    DWORD protection;
    if (!VirtualProtect((void *)slot, sizeof(*slot), PAGE_READWRITE, &protection))
        return false;
    bool installed = InterlockedCompareExchangePointer(slot, (void *)load_class, target) == target;
    DWORD unused;
    VirtualProtect((void *)slot, sizeof(*slot), protection, &unused);
    return installed;
}
