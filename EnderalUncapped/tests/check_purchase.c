#include <assert.h>
#include <stdio.h>
#include <wchar.h>

#include "../source/skill_mastery.c"

static void (*listener)(Message *);

static bool register_listener(uint32_t handle, const char *sender, void (*callback)(Message *))
{
    assert(handle == 1 && strcmp(sender, "SKSE") == 0);
    listener = callback;
    return true;
}

static void *query_interface(uint32_t id)
{
    static const Messaging messaging = {2, register_listener};
    assert(id == messaging_id);
    return (void *)&messaging;
}

static uint32_t plugin_handle(void)
{
    return 1;
}

static uint8_t *target(uint8_t *module, const Site *site)
{
    uint8_t *instruction = module + site->rva;
    assert(memcmp(instruction, site->prefix, site->prefix_size) == 0);
    uint8_t *operand = instruction + site->prefix_size;
    int32_t displacement;
    memcpy(&displacement, operand, sizeof(displacement));
    return operand + 4 + displacement;
}

static float actor_rank;

static float get_actor_rank(const void *owner, int32_t actor_value)
{
    (void)owner;
    (void)actor_value;
    return actor_rank;
}

static void write_fixture(void *target_address, const void *input, size_t size)
{
    DWORD old;
    assert(VirtualProtect(target_address, size, PAGE_EXECUTE_READWRITE, &old));
    memcpy(target_address, input, size);
    assert(VirtualProtect(target_address, size, old, &old));
    assert(FlushInstructionCache(GetCurrentProcess(), target_address, size));
}

static void check_formulas(const wchar_t *path)
{
    HANDLE file = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
    assert(file != INVALID_HANDLE_VALUE);
    HANDLE mapping = CreateFileMappingW(file, NULL, PAGE_READONLY | SEC_IMAGE, 0, 0, NULL);
    assert(mapping);
    uint8_t *game = MapViewOfFile(mapping, FILE_MAP_READ, 0, 0, 0);
    assert(game);
    assert(install_formulas(game));
    const GetActorValue clamp = (GetActorValue)(game + clamped_value_rva);
    const Site charge_site = {enchant_charge_call_rva, {0xe8}, 1, enchant_charge_rva, 0};
    const EnchantCharge charge = (EnchantCharge)target(game, &charge_site);
    assert((uint8_t *)charge != game + enchant_charge_rva);

    const GetActorValue vtable[] = {NULL, get_actor_rank};
    uint8_t player[player_value_owner_offset + sizeof(vtable)] = {0};
    const GetActorValue *vtable_pointer = vtable;
    memcpy(player + player_value_owner_offset, &vtable_pointer, sizeof(vtable_pointer));
    const void *player_pointer = player;
    write_fixture(game + player_rva, &player_pointer, sizeof(player_pointer));
    uint8_t value_info[actor_value_flags_offset + sizeof(uint32_t)] = {0};
    const void *actor_values[25] = {0};
    for (unsigned i = 1; i < ARRAYSIZE(actor_values); ++i)
        actor_values[i] = value_info;
    const void *values_pointer = actor_values;
    write_fixture(game + values_rva, &values_pointer, sizeof(values_pointer));

    const void *owner = player + player_value_owner_offset;
    uint32_t flags = 0x10;
    memcpy(value_info + actor_value_flags_offset, &flags, sizeof(flags));
    actor_rank = 95.0f;
    assert(clamp(owner, 6) == 95.0f);
    actor_rank = 200.0f;
    for (int skill = 6; skill <= 23; ++skill)
        assert(clamp(owner, skill) == 150.0f);
    assert(clamp(&vtable_pointer, 6) == 100.0f);
    assert(clamp(owner, 5) == 100.0f);
    flags = 0x0c;
    memcpy(value_info + actor_value_flags_offset, &flags, sizeof(flags));
    assert(clamp(owner, 6) == 10.0f);
    actor_rank = -5.0f;
    assert(clamp(owner, 6) == 1.0f);

    /* Replace just the mapped fixture's charge function with cost - rank. */
    const uint8_t cost_minus_rank[] = {0xf3, 0x0f, 0x5c, 0xc1, 0xc3};
    write_fixture(game + enchant_charge_rva, cost_minus_rank, sizeof(cost_minus_rank));
    assert(charge(250.0f, 60.0f) == 190.0f);
    float previous = 150.0f;
    for (unsigned rank = 101; rank <= 200; ++rank) {
        const float current = charge(250.0f, (float)rank);
        assert(current < previous && current > 75.0f);
        previous = current;
    }

    UnmapViewOfFile(game);
    CloseHandle(mapping);
    CloseHandle(file);
    puts("Engine formula instructions matched; player, NPC, bounds, and enchantment charge paths passed.");
}

int wmain(int argc, wchar_t **argv)
{
    assert(argc == 5);
    /* Map Baka without running its startup code, which expects SKSE and the game. */
    const bool standalone = wcscmp(argv[3], L"standalone") == 0;
    HMODULE baka = standalone ? NULL : LoadLibraryExW(argv[1], NULL, DONT_RESOLVE_DLL_REFERENCES);
    assert(standalone || (baka && supported_baka(baka)));
    HMODULE plugin = LoadLibraryW(argv[2]);
    assert(plugin);
    const PluginVersion *version = (const void *)GetProcAddress(plugin, "SKSEPlugin_Version");
    typedef bool (*Load)(const Skse *);
    const Load load = (Load)(void *)GetProcAddress(plugin, "SKSEPlugin_Load");
    assert(version && version->runtimes[0] == steam_runtime && load);
    Skse skse = {.query_interface = query_interface, .plugin_handle = plugin_handle};
    assert(!load(&skse));
    skse.runtime_version = steam_runtime;
    assert(load(&skse) && listener);
    if (standalone) {
        listener(&(Message){.type = post_post_load});
        check_formulas(argv[4]);
        return 0;
    }

    uint8_t *module = (uint8_t *)baka;
    for (size_t i = 0; i < ARRAYSIZE(sites); ++i)
        assert(target(module, &sites[i]) == module + sites[i].old_target);
    const bool conflict = wcscmp(argv[3], L"conflict") == 0;
    if (conflict) {
        uint8_t *operand = module + sites[1].rva + sites[1].prefix_size;
        DWORD old;
        assert(VirtualProtect(operand, 4, PAGE_EXECUTE_READWRITE, &old));
        operand[0] ^= 1;
        assert(VirtualProtect(operand, 4, old, &old));
    }

    Message message = {.type = post_post_load};
    listener(&message);
    if (conflict) {
        assert(target(module, &sites[0]) == module + stock_price_rva);
        assert(target(module, &sites[2]) == module + sites[2].old_target);
        puts("A conflicting purchase branch prevented all edits.");
        return 0;
    }

    uint8_t *relay = target(module, &sites[0]);
    assert(relay != module + stock_price_rva && relay == target(module, &sites[1]));
    assert(target(module, &sites[2]) == relay + 16);
    float cap;
    memcpy(&cap, relay + 16, sizeof(cap));
    assert(cap == 200.0f);
    memcpy(&cap, module + sites[2].old_target, sizeof(cap));
    assert(cap == 100.0f);

    /* Supply a constant result from the stock price routine in this process.
       The released DLL's relay and quote run without the game's economy. */
    uint8_t *stock_price = module + stock_price_rva;
    const uint8_t quote_1000[] = {0xb8, 0xe8, 0x03, 0, 0, 0xc3};
    DWORD old;
    assert(VirtualProtect(stock_price, sizeof(quote_1000), PAGE_EXECUTE_READWRITE, &old));
    memcpy(stock_price, quote_1000, sizeof(quote_1000));
    assert(VirtualProtect(stock_price, sizeof(quote_1000), old, &old));
    assert(FlushInstructionCache(GetCurrentProcess(), stock_price, sizeof(quote_1000)));

    const uint8_t quote_base[] = {0x8b, 0xc2, 0xc3};
    write_fixture(module + barter_price_rva, quote_base, sizeof(quote_base));
    union {
        uint8_t bytes[book_costs_offset + skill_count * book_tier_count * sizeof(int32_t)];
        float alignment;
    } manager = {0};
    const int32_t sneak_book = 910, rhetoric_book = 350;
    memcpy(manager.bytes + book_costs_offset + (rhetoric_index * book_tier_count + 3) * sizeof(int32_t),
           &sneak_book, sizeof(sneak_book));
    memcpy(manager.bytes + book_costs_offset + (sneak_index * book_tier_count + 3) * sizeof(int32_t),
           &rhetoric_book, sizeof(rhetoric_book));
    const GetPrice purchase_price = (GetPrice)relay;
    for (int skill = 0; skill < skill_count; ++skill) {
        uint8_t *base = manager.bytes + base_levels_offset + skill * skill_data_stride;
        const float rank99 = 99.0f;
        memcpy(base, &rank99, sizeof(rank99));
        assert(purchase_price(manager.bytes, skill) == 1000);
        int previous = skill == sneak_index ? sneak_book : (skill == rhetoric_index ? rhetoric_book : 1000);
        double expected = previous;
        for (int rank = 101; rank <= mastery_cap; ++rank) {
            const float current_rank = (float)(rank - 1);
            memcpy(base, &current_rank, sizeof(current_rank));
            expected *= 1.05;
            const int price = purchase_price(manager.bytes, skill);
            assert(price == (int)round(expected) && price > previous);
            previous = price;
        }
    }
    assert(mastery_price(INT32_MAX, 100) == INT32_MAX);
    assert(mastery_price(1200, 124) == 4064);
    puts("Both Baka purchase paths share the verified price relay for all 18 skills, ranks 101-200.");
    check_formulas(argv[4]);
    return 0;
}
