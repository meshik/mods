Scriptname ETR_CombatMCM extends SKI_ConfigBase

Actor Player
MagicEffect Property NativeCooldown Auto
FormList Property ReviewedTalents Auto
FormList Property ReviewedSpells Auto
FormList Property LearningPerks Auto
FormList Property PlayableRaces Auto

; Store Form identities. Updating the display order or a talent's rank leaves
; the saved selections associated with the same shouts.
Shout[] choices
Bool enabled = False
Bool pauseSneaking = True
Bool requireDrawn = True
Float entryDelay = 2.0
Int generation
Bool watching
Bool ticking
Float enteredAt = -1.0
Shout manualShout
Float manualUntil
Int nextSlot
String rotationStatus = "Disabled"
Int enabledOption
Int sneakOption
Int drawnOption
Int delayOption
Int clearOption
Int resetOption
Int[] talentOptions

Int Function GetVersion()
    Return 1
EndFunction

Event OnConfigInit()
    ModName = "Enderal Talent Rotation"
    EnsureChoices()
EndEvent

Event OnGameReload()
    Parent.OnGameReload()
    Player = Game.GetPlayer()
    EnsureChoices()
    generation += 1
    enteredAt = -1.0
    manualShout = None
    manualUntil = 0.0
    nextSlot = 0
    UnregisterForKey(68)
    RegisterForKey(68)
    RefreshWatching()
EndEvent

Function EnsureChoices()
    ; An uninitialized Papyrus array has length zero. Comparing it to None
    ; emits a cast to Shout[] that the runtime rejects before allocation.
    If choices.Length == 0
        choices = New Shout[16]
    EndIf
EndFunction

Function RefreshWatching()
    Bool ready = enabled && HasSelection()
    If ready
        If SKSE.GetPluginVersion("Enderal Talent Rotation") < 1
            rotationStatus = "Talent Rotation DLL missing or incompatible"
            ready = False
        ElseIf SKSE.GetPluginVersion("Dual Casting Fix") < 1
            rotationStatus = "Dual Casting Fix required"
            ready = False
        ElseIf SKSE.GetPluginVersion("powerofthree's Papyrus Extender") < 1
            rotationStatus = "Papyrus Extender required"
            ready = False
        Else
            rotationStatus = "Waiting for combat"
        EndIf
    ElseIf enabled
        rotationStatus = "Select a talent"
    Else
        rotationStatus = "Disabled"
    EndIf
    UnregisterForUpdate()
    UnregisterForActorAction(3)
    UnregisterForActorAction(4)
    watching = ready
    If ready
        RegisterForActorAction(3)
        RegisterForActorAction(4)
        If !ticking
            RegisterForSingleUpdate(0.25)
        EndIf
    Else
        enteredAt = -1.0
    EndIf
EndFunction

Bool Function HasSelection()
    Int i = 0
    While i < choices.Length
        If choices[i]
            Return True
        EndIf
        i += 1
    EndWhile
    Return False
EndFunction

Event OnKeyDown(Int keyCode)
    If keyCode == 68 && enabled && !Utility.IsInMenuMode() && !UI.IsMenuOpen("Console")
        enabled = False
        generation += 1
        RefreshWatching()
        Debug.Notification("Enderal Talent Rotation disabled")
    EndIf
EndEvent

Event OnActorAction(Int actionType, Actor actorRef, Form source, Int actionSlot)
    Shout used = source as Shout
    If watching && actorRef == Player && used
        manualShout = used
        manualUntil = Utility.GetCurrentRealTime() + 1.0
    EndIf
EndEvent

Bool Function IsLearned(Int slot, Shout talent)
    If !talent || !Player.HasSpell(talent)
        Return False
    EndIf
    WordOfPower word = talent.GetNthWordOfPower(0)
    Return word && Game.IsWordUnlocked(word) && Player.HasPerk(LearningPerks.GetAt(slot) as Perk)
EndFunction

Bool Function ControlsReady()
    If !Player.Is3DLoaded() || Player.IsDead() || Player.IsBleedingOut() || Player.IsUnconscious() || Player.IsSwimming() || Player.IsOnMount() || Player.IsInKillMove()
        Return False
    EndIf
    If !PlayableRaces.HasForm(Player.GetRace()) || !Game.IsFightingControlsEnabled() || !Game.IsMovementControlsEnabled()
        Return False
    EndIf
    If (pauseSneaking && Player.IsSneaking()) || (requireDrawn && !Player.IsWeaponDrawn())
        Return False
    EndIf
    Return !Utility.IsInMenuMode() && !UI.IsMenuOpen("Console") && !UI.IsMenuOpen("Dialogue Menu") && !UI.IsMenuOpen("Loading Menu") && !UI.IsMenuOpen("Journal Menu") && !UI.IsMenuOpen("InventoryMenu") && !UI.IsMenuOpen("MagicMenu") && !UI.IsMenuOpen("FavoritesMenu") && !UI.IsMenuOpen("MapMenu") && !UI.IsMenuOpen("TweenMenu") && !UI.IsMenuOpen("ContainerMenu") && !UI.IsMenuOpen("BarterMenu") && !UI.IsMenuOpen("Crafting Menu")
EndFunction

Bool Function CanCommit(Int slot, Int token, Shout talent, Spell originalSpell)
    If token != generation || !watching || !Player.IsInCombat() || !ControlsReady()
        Return False
    EndIf
    If choices.Find(talent) < 0 || !IsLearned(slot, talent)
        Return False
    EndIf
    If Player.GetEquippedShout() == talent
        If ShoutInputDown() || Player.GetAnimationVariableBool("IsShouting") || (manualShout == talent && Utility.GetCurrentRealTime() < manualUntil)
            Return False
        EndIf
    EndIf
    Return originalSpell == talent.GetNthSpell(0) && token == generation && watching && Player.IsInCombat()
EndFunction

Bool Function ShoutInputDown()
    ; This only observes the player's real shout input. 0/1/2 are keyboard,
    ; mouse and gamepad respectively in SKSE's GetMappedKey.
    Int device = 0
    While device < 3
        Int code = Input.GetMappedKey("Shout", device)
        If code >= 0 && Input.IsKeyPressed(code)
            Return True
        EndIf
        device += 1
    EndWhile
    Return False
EndFunction

Event OnUpdate()
    If ticking || !watching
        Return
    EndIf
    ticking = True
    Float interval = Tick(generation)
    ticking = False
    If watching
        RegisterForSingleUpdate(interval)
    EndIf
EndEvent

Float Function Tick(Int token)
    If !Player || Player.IsDead() || !Player.IsInCombat()
        enteredAt = -1.0
        rotationStatus = "Waiting for combat"
        Return 0.25
    EndIf
    Float now = Utility.GetCurrentRealTime()
    If enteredAt < 0.0 || now < enteredAt
        enteredAt = now
    EndIf
    Float waitFor = entryDelay - (now - enteredAt)
    If waitFor > 0.0
        rotationStatus = "Combat entry delay"
        If waitFor < 0.25
            Return waitFor
        EndIf
        Return 0.25
    EndIf
    If !ControlsReady()
        rotationStatus = "Paused by combat conditions"
        Return 0.30
    EndIf

    _00E_Game_TalentCooldownSC bridge = GetCooldown()
    If !bridge
        rotationStatus = "Waiting for native cooldown effect"
        Return 1.0
    EndIf
    If bridge.ETR_BridgeVersion() != 1
        watching = False
        UnregisterForActorAction(3)
        UnregisterForActorAction(4)
        rotationStatus = "Enderal cooldown script is incompatible or overridden"
        Return 1.0
    EndIf

    Int count = ReviewedTalents.GetSize()
    Int visited = 0
    waitFor = 0.65
    rotationStatus = "Watching native cooldowns"
    While visited < count && watching && token == generation
        Int slot = (nextSlot + visited) % count
        Shout talent = ReviewedTalents.GetAt(slot) as Shout
        If talent && choices.Find(talent) >= 0 && IsLearned(slot, talent)
            Spell originalSpell = ReviewedSpells.GetAt(slot) as Spell
            If originalSpell && originalSpell == talent.GetNthSpell(0) && !originalSpell.IsHostile()
                Float remaining = bridge.ETR_TryActivate(Self, slot, token, talent, originalSpell)
                If remaining == 0.0
                    nextSlot = (slot + 1) % count
                    rotationStatus = "Requested " + talent.GetName()
                    Return 0.20
                ElseIf remaining == -2.0
                    rotationStatus = "Native cooldown unavailable for " + talent.GetName()
                ElseIf remaining > 0.0 && remaining < waitFor
                    waitFor = remaining
                EndIf
            EndIf
        EndIf
        visited += 1
    EndWhile
    If waitFor < 0.15
        Return 0.15
    EndIf
    Return waitFor
EndFunction

_00E_Game_TalentCooldownSC Function GetCooldown()
    If !NativeCooldown || !Player.HasMagicEffect(NativeCooldown)
        Return None
    EndIf
    ActiveMagicEffect[] instances = PO3_SKSEFunctions.GetActiveMagicEffects(Player, NativeCooldown)
    If instances.Length == 1
        Return instances[0] as _00E_Game_TalentCooldownSC
    EndIf
    Return None
EndFunction

Event OnPageReset(String page)
    EnsureChoices()
    talentOptions = New Int[16]
    SetCursorFillMode(TOP_TO_BOTTOM)
    enabledOption = AddToggleOption("Enable automation", enabled)
    AddTextOption("Status", rotationStatus, OPTION_FLAG_DISABLED)
    AddTextOption("Emergency disable", "F10", OPTION_FLAG_DISABLED)
    sneakOption = AddToggleOption("Pause while sneaking", pauseSneaking)
    drawnOption = AddToggleOption("Require weapons drawn", requireDrawn)
    delayOption = AddSliderOption("Combat start delay", entryDelay, "{1} s")
    clearOption = AddTextOption("Clear selection", "Clear")
    resetOption = AddTextOption("Reset settings and selection", "Reset")
    SetCursorPosition(1)
    AddHeaderOption("Learned combat talents")
    Int i = 0
    Int shown = 0
    While i < ReviewedTalents.GetSize()
        talentOptions[i] = -1
        Shout talent = ReviewedTalents.GetAt(i) as Shout
        If IsLearned(i, talent)
            talentOptions[i] = AddToggleOption(talent.GetName(), choices.Find(talent) >= 0)
            shown += 1
        EndIf
        i += 1
    EndWhile
    If shown == 0
        AddTextOption("No eligible learned talents", "", OPTION_FLAG_DISABLED)
    EndIf
EndEvent

Event OnOptionSelect(Int option)
    If option == enabledOption
        enabled = !enabled
    ElseIf option == sneakOption
        pauseSneaking = !pauseSneaking
    ElseIf option == drawnOption
        requireDrawn = !requireDrawn
    ElseIf option == clearOption || option == resetOption
        choices = New Shout[16]
        If option == resetOption
            enabled = False
            pauseSneaking = True
            requireDrawn = True
            entryDelay = 2.0
        EndIf
    Else
        Int slot = talentOptions.Find(option)
        If slot < 0 || slot >= ReviewedTalents.GetSize()
            Return
        EndIf
        Shout talent = ReviewedTalents.GetAt(slot) as Shout
        If !IsLearned(slot, talent)
            Return
        EndIf
        Int index = choices.Find(talent)
        If index >= 0
            choices[index] = None
        Else
            index = choices.Find(None)
            If index >= 0
                choices[index] = talent
            EndIf
        EndIf
    EndIf
    generation += 1
    RefreshWatching()
    ForcePageReset()
EndEvent

Event OnOptionSliderOpen(Int option)
    If option == delayOption
        SetSliderDialogStartValue(entryDelay)
        SetSliderDialogDefaultValue(2.0)
        SetSliderDialogRange(0.0, 30.0)
        SetSliderDialogInterval(0.5)
    EndIf
EndEvent

Event OnOptionSliderAccept(Int option, Float value)
    If option == delayOption
        entryDelay = value
        generation += 1
        SetSliderOptionValue(option, value, "{1} s")
    EndIf
EndEvent
