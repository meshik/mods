#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <bcrypt.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <string.h>

enum {
    steam_runtime = 0x01070680,
    messaging_id = 5,
    post_post_load = 1,
    first_skill = 0,
    skill_count = 18,
    base_levels_offset = 4,
    skill_data_stride = 12,
    stock_price_rva = 0xeb30,
    barter_price_rva = 0xe2b0,
    sneak_index = 9,
    rhetoric_index = 11,
    book_costs_offset = 0x948,
    book_tier_count = 4,
    player_rva = 0x3230778,
    player_value_owner_offset = 0xb8,
    values_rva = 0x219dec8,
    actor_value_flags_offset = 0x60,
    clamped_value_rva = 0x447180,
    enchant_charge_rva = 0x4218b0,
    enchant_charge_call_rva = 0x927603,
    mastery_cap = 200
};

/* Public SKSE PluginAPI layouts. */
typedef struct {
    uint32_t skse_version, runtime_version, editor_version, is_editor;
    void *(*query_interface)(uint32_t);
    uint32_t (*plugin_handle)(void);
} Skse;

typedef struct {
    const char *sender;
    uint32_t type, data_length;
    void *data;
} Message;

typedef struct {
    uint32_t version;
    bool (*register_listener)(uint32_t, const char *, void (*)(Message *));
} Messaging;

typedef struct {
    uint32_t data_version, plugin_version;
    char name[256], author[256], support_email[252];
    uint32_t independence_ex, independence, runtimes[16], required_skse;
} PluginVersion;

_Static_assert(sizeof(PluginVersion) == 0x350, "SKSE plugin version ABI");

__declspec(dllexport) PluginVersion SKSEPlugin_Version = {
    .data_version = 1, .plugin_version = 2, .name = "Enderal Uncapped",
    .runtimes = { steam_runtime }
};

typedef int32_t (*GetPrice)(const void *, int32_t);
static GetPrice original_price;
static GetPrice barter_price;
typedef float (*GetActorValue)(const void *, int32_t);
typedef float (*EnchantCharge)(float, float);
static EnchantCharge original_enchant_charge;
static const uint8_t *const *player_singleton;
static const uint8_t *const *const *value_list;

static float skill_for_clamped_formula(float rank)
{
    /* Full slope at 100, then diminishing returns in the formulas that
       assumed inputs between 0 and 100. At rank 200 they read 150. */
    return 200.0f - 10000.0f / rank;
}

static float clamped_value(const void *owner, int32_t actor_value)
{
    const GetActorValue get = (*(GetActorValue *const *)owner)[1];
    const float value = get(owner, actor_value);
    uint32_t flags;
    /* The actor value list starts with an eight-byte header, then its pointers. */
    memcpy(&flags, (*value_list)[actor_value + 1] + actor_value_flags_offset, sizeof(flags));
    if (flags & 0x10) {
        if (actor_value >= 6 && actor_value <= 23 && value > 100.0f &&
            *player_singleton && owner == *player_singleton + player_value_owner_offset)
            return skill_for_clamped_formula(value);
        return fmaxf(0.0f, fminf(value, 100.0f));
    }
    if (flags & 0x08)
        return fmaxf((flags & 0x04) ? 1.0f : 0.0f, fminf(value, 10.0f));
    return value;
}

static float enchant_charge(float cost, float rank)
{
    if (!(rank > 100.0f))
        return original_enchant_charge(cost, rank);

    /* Continue the installed game's rate at 100 without letting the
       vanilla function reach zero or become negative at high ranks. */
    const float at100 = original_enchant_charge(cost, 100.0f);
    const float at101 = original_enchant_charge(cost, 101.0f);
    if (at100 <= 0.0f || at101 >= at100)
        return at100;
    const float rate = fmaxf(0.90f, at101 / at100);
    return at100 * (0.5f + 0.5f * powf(rate, 2.0f * (rank - 100.0f)));
}

static int32_t mastery_price(int32_t price, float base_level)
{
    if (!(base_level >= 100.0f) || price <= 0)
        return price;

    /* base_level 100 buys rank 101. Integer rounding happens after compounding
       against Baka's current Master-tier price, which includes barter. */
    const int steps = (int)fminf(base_level, mastery_cap - 1) - 99;
    const double scaled = price * pow(1.05, steps);
    return scaled >= INT32_MAX ? INT32_MAX : (int32_t)round(scaled);
}

static int32_t quote(const void *manager, int32_t skill)
{
    if (skill < first_skill || skill >= skill_count)
        return INT32_MAX;

    float level;
    memcpy(&level, (const uint8_t *)manager + base_levels_offset + skill * skill_data_stride, sizeof(level));
    if (level >= 100.0f && (skill == sneak_index || skill == rhetoric_index)) {
        /* Baka 1.1.0 stores the Speech and Sneak book arrays in reverse order. */
        const int correct_slot = skill == sneak_index ? rhetoric_index : sneak_index;
        const size_t master_offset = book_costs_offset + (correct_slot * book_tier_count + 3) * sizeof(int32_t);
        int32_t master_price;
        memcpy(&master_price, (const uint8_t *)manager + master_offset, sizeof(master_price));
        return mastery_price(barter_price(manager, master_price), level);
    }
    return mastery_price(original_price(manager, skill), level);
}

typedef struct {
    uint32_t rva;
    uint8_t prefix[3];
    uint8_t prefix_size;
    uint32_t old_target;
    uint8_t relay_offset;
} Site;

/* The two price calls feed both Baka's confirmation prompt and final charge.
   The shared comparison is scoped to direct purchases. Redirect its operand
   so the 100.0 constant remains available to Baka's barter formulas. */
static const Site sites[] = {
    {0x1100a, {0xe8}, 1, stock_price_rva, 0},
    {0x1127a, {0xe8}, 1, stock_price_rva, 0},
    {0x115d6, {0x0f, 0x2f, 0x05}, 3, 0x58060, 16}
};

static bool supported_baka(HMODULE module)
{
    static const uint8_t expected[32] = {
        0xa4,0x27,0xac,0xf8,0x97,0x43,0x8d,0xcc,0x4a,0xf0,0x0c,0xb4,0xa6,0xdd,0xc9,0xca,
        0x99,0xed,0xd9,0x2f,0x68,0xad,0x37,0xe6,0xdd,0x37,0xd3,0xf6,0x5d,0xea,0x9b,0x81
    };
    wchar_t path[32768];
    const DWORD length = GetModuleFileNameW(module, path, ARRAYSIZE(path));
    if (!length || length >= ARRAYSIZE(path))
        return false;
    HANDLE file = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_DELETE,
                              NULL, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (file == INVALID_HANDLE_VALUE)
        return false;

    LARGE_INTEGER size;
    HANDLE mapping = NULL;
    if (GetFileSizeEx(file, &size) && size.QuadPart == 599552)
        mapping = CreateFileMappingW(file, NULL, PAGE_READONLY, 0, 0, NULL);
    void *bytes = mapping ? MapViewOfFile(mapping, FILE_MAP_READ, 0, 0, 0) : NULL;
    BCRYPT_ALG_HANDLE algorithm;
    uint8_t digest[32];
    bool matches = false;
    if (bytes && BCryptOpenAlgorithmProvider(&algorithm, BCRYPT_SHA256_ALGORITHM, NULL, 0) >= 0) {
        matches = BCryptHash(algorithm, NULL, 0, bytes, (ULONG)size.QuadPart,
                             digest, sizeof(digest)) >= 0 &&
                  memcmp(digest, expected, sizeof(digest)) == 0;
        BCryptCloseAlgorithmProvider(algorithm, 0);
    }
    if (bytes)
        UnmapViewOfFile(bytes);
    if (mapping)
        CloseHandle(mapping);
    CloseHandle(file);
    return matches;
}

static uint8_t *make_relay(const uint8_t *origin, const void *destination)
{
    SYSTEM_INFO info;
    GetSystemInfo(&info);
    const uintptr_t alignment = info.dwAllocationGranularity;
    const uintptr_t start = (uintptr_t)origin & ~(alignment - 1);
    const uintptr_t limit = start + INT32_MAX - alignment;
    uintptr_t cursor = start;
    MEMORY_BASIC_INFORMATION region;

    while (cursor < limit && VirtualQuery((const void *)cursor, &region, sizeof(region))) {
        if (region.State == MEM_FREE) {
            uint8_t *relay = VirtualAlloc((void *)cursor, info.dwPageSize,
                                          MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE);
            if (relay) {
                /* RIP-indirect JMP preserves the caller's arguments. */
                const uint8_t jump[] = {0xff, 0x25, 0, 0, 0, 0};
                const float cap = mastery_cap;
                memcpy(relay, jump, sizeof(jump));
                memcpy(relay + sizeof(jump), &destination, sizeof(destination));
                memcpy(relay + 16, &cap, sizeof(cap));
                DWORD unused;
                if (VirtualProtect(relay, info.dwPageSize, PAGE_EXECUTE_READ, &unused) &&
                    FlushInstructionCache(GetCurrentProcess(), relay, info.dwPageSize))
                    return relay;
                VirtualFree(relay, 0, MEM_RELEASE);
                return NULL;
            }
        }
        const uintptr_t end = (uintptr_t)region.BaseAddress + region.RegionSize;
        if (end <= cursor)
            break;
        cursor = (end + alignment - 1) & ~(alignment - 1);
    }
    return NULL;
}

typedef struct {
    uint8_t *operand;
    int32_t displacement;
    DWORD protection;
} Edit;

/* Each callsite is committed only when the whole set is writable. */
static bool apply_edits(Edit *edits, size_t count)
{
    size_t writable = 0;
    while (writable < count &&
           VirtualProtect(edits[writable].operand, 4, PAGE_EXECUTE_READWRITE, &edits[writable].protection))
        ++writable;
    const bool ready = writable == count;
    if (ready) {
        for (size_t i = 0; i < count; ++i)
            memcpy(edits[i].operand, &edits[i].displacement, sizeof(int32_t));
        FlushInstructionCache(GetCurrentProcess(), NULL, 0);
    }
    while (writable) {
        const Edit edit = edits[--writable];
        DWORD unused;
        VirtualProtect(edit.operand, 4, edit.protection, &unused);
    }
    return ready;
}

static bool install(uint8_t *module)
{
    static const uint8_t price_entry[] = {0xf3,0x0f,0x10,0x05,0x14,0x95,0x04,0x00,0x48,0x63,0xd2};
    static const uint8_t barter_entry[] = {0x48,0x8b,0xc4,0x48,0x89,0x58,0x08,0x55,0x56,0x57};
    float original_cap;
    memcpy(&original_cap, module + sites[2].old_target, sizeof(original_cap));
    if (original_cap != 100.0f ||
        memcmp(module + stock_price_rva, price_entry, sizeof(price_entry)) != 0 ||
        memcmp(module + barter_price_rva, barter_entry, sizeof(barter_entry)) != 0)
        return false;

    Edit edits[ARRAYSIZE(sites)];
    for (size_t i = 0; i < ARRAYSIZE(sites); ++i) {
        const Site *site = &sites[i];
        uint8_t *instruction = module + site->rva;
        uint8_t *operand = instruction + site->prefix_size;
        int32_t displacement;
        memcpy(&displacement, operand, sizeof(displacement));
        if (memcmp(instruction, site->prefix, site->prefix_size) != 0 ||
            displacement != (int32_t)site->old_target - (int32_t)site->rva - site->prefix_size - 4)
            return false;
        edits[i].operand = operand;
    }

    uint8_t *relay = make_relay(module + stock_price_rva, quote);
    if (!relay)
        return false;
    for (size_t i = 0; i < ARRAYSIZE(edits); ++i) {
        const intptr_t next = (intptr_t)(edits[i].operand + 4);
        const intptr_t displacement = (intptr_t)(relay + sites[i].relay_offset) - next;
        if (displacement < INT32_MIN || displacement > INT32_MAX) {
            VirtualFree(relay, 0, MEM_RELEASE);
            return false;
        }
        edits[i].displacement = (int32_t)displacement;
    }

    original_price = (GetPrice)(module + stock_price_rva);
    barter_price = (GetPrice)(module + barter_price_rva);
    if (apply_edits(edits, ARRAYSIZE(edits)))
        return true;
    VirtualFree(relay, 0, MEM_RELEASE);
    return false;
}

static bool install_formulas(uint8_t *game)
{
    const IMAGE_DOS_HEADER *dos = (const void *)game;
    const IMAGE_NT_HEADERS64 *header = (const void *)(game + dos->e_lfanew);
    if (dos->e_magic != IMAGE_DOS_SIGNATURE || header->Signature != IMAGE_NT_SIGNATURE ||
        header->FileHeader.TimeDateStamp != 0x6a8c7046 || header->OptionalHeader.SizeOfImage != 0x3929000)
        return false;

    const uint8_t clamp_prefix[] = {
        0x40,0x53,0x48,0x83,0xec,0x20,0x48,0x8b,0x01,0x48,0x63,0xda,0x8b,0xd3,0xff,0x50,0x08,
        0x48,0x8b,0x05,0x30,0x6d,0xd5,0x01,0x0f,0x28,0xc8,0x48,0x8b,0x4c,0xd8,0x08,0x8b,0x51,0x60
    };
    const uint8_t charge_prefix[] = {0x48,0x83,0xec,0x48,0x0f,0x29,0x74,0x24,0x30,0x0f,0x29,0x7c,0x24,0x20};
    const uint8_t charge_call[] = {0xe8,0xa8,0xa2,0xaf,0xff};
    uint8_t *clamp = game + clamped_value_rva;
    uint8_t *charge = game + enchant_charge_call_rva;
    if (memcmp(clamp, clamp_prefix, sizeof(clamp_prefix)) != 0 ||
        memcmp(game + enchant_charge_rva, charge_prefix, sizeof(charge_prefix)) != 0 ||
        memcmp(charge, charge_call, sizeof(charge_call)) != 0)
        return false;

    uint8_t *relay = make_relay(charge, enchant_charge);
    if (!relay)
        return false;
    const intptr_t displacement = (intptr_t)relay - (intptr_t)(charge + sizeof(charge_call));
    const uint8_t jump[] = {0xff, 0x25, 0, 0, 0, 0};
    const GetActorValue clamp_destination = clamped_value;
    const size_t clamp_size = sizeof(jump) + sizeof(clamp_destination);
    DWORD clamp_protection, unused;
    if (displacement < INT32_MIN || displacement > INT32_MAX ||
        !VirtualProtect(clamp, clamp_size, PAGE_EXECUTE_READWRITE, &clamp_protection)) {
        VirtualFree(relay, 0, MEM_RELEASE);
        return false;
    }

    player_singleton = (const void *)(game + player_rva);
    value_list = (const void *)(game + values_rva);
    original_enchant_charge = (EnchantCharge)(game + enchant_charge_rva);
    Edit edit = {charge + 1, (int32_t)displacement, 0};
    const bool ready = apply_edits(&edit, 1);
    if (ready) {
        memcpy(clamp, jump, sizeof(jump));
        memcpy(clamp + sizeof(jump), &clamp_destination, sizeof(clamp_destination));
        FlushInstructionCache(GetCurrentProcess(), clamp, clamp_size);
    }
    VirtualProtect(clamp, clamp_size, clamp_protection, &unused);
    if (!ready)
        VirtualFree(relay, 0, MEM_RELEASE);
    return ready;
}

static void log_status(const char *formulas, const char *purchases)
{
    OutputDebugStringA(formulas);
    OutputDebugStringA(purchases);
    wchar_t path[MAX_PATH];
    const wchar_t suffix[] = L"\\Enderal Special Edition\\EnderalUncapped.log";
    const DWORD length = GetEnvironmentVariableW(L"LOCALAPPDATA", path, ARRAYSIZE(path));
    if (!length || length + ARRAYSIZE(suffix) > ARRAYSIZE(path))
        return;
    memcpy(path + length, suffix, sizeof(suffix));
    HANDLE log = CreateFileW(path, GENERIC_WRITE, FILE_SHARE_READ, NULL,
                             CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (log != INVALID_HANDLE_VALUE) {
        DWORD written;
        WriteFile(log, formulas, (DWORD)strlen(formulas), &written, NULL);
        WriteFile(log, purchases, (DWORD)strlen(purchases), &written, NULL);
        CloseHandle(log);
    }
}

static void on_message(Message *message)
{
    if (message->type != post_post_load)
        return;

    const bool has_formula_mod = GetModuleHandleW(L"SkyrimUncapper.dll") ||
                                 GetModuleHandleW(L"BeyondMastery.dll") ||
                                 GetModuleHandleW(L"CharacterProgressionControl.dll") ||
                                 GetModuleHandleW(L"AGH_SkillUncapper.dll");
    const char *formulas = "Engine formula sites differ from the supported runtime.\r\n";
    if (has_formula_mod)
        formulas = "The installed formula mod controls effect scaling.\r\n";
    else if (install_formulas((uint8_t *)GetModuleHandleW(NULL)))
        formulas = "Post-100 engine effect scaling is enabled.\r\n";

    HMODULE baka = GetModuleHandleW(L"BakaHeroMenu.dll");
    const char *purchases = "Baka Hero Menu is absent. Use Masterwork Manuals for post-100 training.\r\n";
    if (baka) {
        if (supported_baka(baka) && install((uint8_t *)baka))
            purchases = "Baka Hero Menu purchases through rank 200 use 5% gold growth.\r\n";
        else
            purchases = "Baka's DLL or purchase instructions differ from the supported build.\r\n";
    }
    log_status(formulas, purchases);
}

__declspec(dllexport) bool SKSEPlugin_Load(const Skse *skse)
{
    if (!skse || skse->is_editor || skse->runtime_version != steam_runtime)
        return false;
    const Messaging *messaging = skse->query_interface(messaging_id);
    return messaging && messaging->version >= 2 &&
           messaging->register_listener(skse->plugin_handle(), "SKSE", on_message);
}
