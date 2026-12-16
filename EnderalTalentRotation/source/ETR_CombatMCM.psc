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
Bool recalled
Int nextSlot
String rotationStatus = "Disabled"
Int enabledOption
Int sneakOption
Int drawnOption
Int delayOption
Int clearOption
Int resetOption
Int[] talentOptions
Bool protectBystanders = True
Float checkRadius = 2400.0
Int protectOption
Int radiusOption
Bool areaBlocked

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
    If choices.Length < 32
        Shout[] expanded = New Shout[32]
        Int i = 0
        While i < choices.Length
            expanded[i] = choices[i]
            i += 1
        EndWhile
        choices = expanded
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
    Form grant = LearningPerks.GetAt(slot)
    If !word || !Game.IsWordUnlocked(word) || !grant
        Return False
    EndIf
    If grant == talent
        Return True ; Call Apparition is granted directly by the trinket quest
    EndIf
    If grant as Spell
        Return Player.HasSpell(grant as Spell)
    EndIf
    Return Player.HasPerk(grant as Perk)
EndFunction

Form Function ForgottenStories(Int id)
    Return Game.GetFormFromFile(id, "Enderal - Forgotten Stories.esm")
EndFunction

Bool Function InWolfForm()
    Return Player.GetRace() == ForgottenStories(0x02EE47)
EndFunction

; Slot order is checked against the builder by the contract tests. Check
; these conditions only once recovery expires, before reserving the timer.
Bool Function CanApply(Int slot, Spell originalSpell)
    If (slot >= 18) != InWolfForm()
        Return False
    EndIf
    If slot >= 5 && Player.HasMagicEffect(originalSpell.GetNthEffectMagicEffect(0))
        Return False
    EndIf
    If slot == 5 ; Well of Life clears essential status on expiry
        ActorBase base = Player.GetActorBase()
        Return !base.IsEssential() && !base.IsProtected()
    ElseIf slot == 12 ; Fire Arrow
        Return Player.GetEquippedItemType(1) == 7 && PO3_SKSEFunctions.GetEquippedAmmo(Player)
    ElseIf slot == 13 || slot == 14 ; Never cancel or replace an active stance
        Return !Player.HasPerk(Game.GetForm(0x066861) as Perk) && !Player.HasPerk(Game.GetForm(0x066866) as Perk)
    ElseIf slot == 16 || slot == 17 ; United Souls and Call Apparition
        _FS_Phasmalist_ControlQuest control = ForgottenStories(0x01EC71) as _FS_Phasmalist_ControlQuest
        GlobalVariable tankMode = ForgottenStories(0x01E9FA) as GlobalVariable
        If !control || !tankMode || tankMode.GetValue() != 0 || !control.IsApparitionSpawned() || control.IsApparitionChangingSummonStatus()
            Return False
        EndIf
        Actor apparition = control.GetApparitionFailsafeRef()
        If slot == 17
            Return apparition && !recalled
        EndIf
        Return apparition && !apparition.HasMagicEffect(ForgottenStories(0x02F1A3) as MagicEffect)
    ElseIf slot == 20 ; Switch Instinct only turns detection on
        GlobalVariable switchedOff = ForgottenStories(0x02EFD5) as GlobalVariable
        Return switchedOff && switchedOff.GetValueInt() != 0
    EndIf
    Return True
EndFunction

Bool Function ControlsReady()
    If !Player.Is3DLoaded() || Player.IsDead() || Player.IsBleedingOut() || Player.IsUnconscious() || Player.IsSwimming() || Player.IsOnMount() || Player.IsInKillMove()
        Return False
    EndIf
    If (!PlayableRaces.HasForm(Player.GetRace()) && !InWolfForm()) || !Game.IsFightingControlsEnabled() || !Game.IsMovementControlsEnabled()
        Return False
    EndIf
    If (pauseSneaking && Player.IsSneaking()) || (requireDrawn && !Player.IsWeaponDrawn())
        Return False
    EndIf
    Return !Utility.IsInMenuMode() && !UI.IsMenuOpen("Console") && !UI.IsMenuOpen("Dialogue Menu") && !UI.IsMenuOpen("Loading Menu") && !UI.IsMenuOpen("Journal Menu") && !UI.IsMenuOpen("InventoryMenu") && !UI.IsMenuOpen("MagicMenu") && !UI.IsMenuOpen("FavoritesMenu") && !UI.IsMenuOpen("MapMenu") && !UI.IsMenuOpen("TweenMenu") && !UI.IsMenuOpen("ContainerMenu") && !UI.IsMenuOpen("BarterMenu") && !UI.IsMenuOpen("Crafting Menu")
EndFunction

Bool Function HasNearbyBystander()
    ; ACHR (62) includes creatures and summons. Keep the loaded references local.
    ObjectReference[] nearby = PO3_SKSEFunctions.FindAllReferencesOfFormType(Player, 62, checkRadius)
    Int i = nearby.Length
    While i > 0
        i -= 1
        Actor other = nearby[i] as Actor
        If other && other != Player && !other.IsDead() && !other.IsDisabled() && !other.IsHostileToActor(Player)
            Return True
        EndIf
    EndWhile
    Return False
EndFunction

Bool Function CanCommit(Int slot, Int token, Shout talent, Spell originalSpell)
    If token != generation || !watching || !Player.IsInCombat() || !ControlsReady()
        Return False
    EndIf
    If choices.Find(talent) < 0 || !IsLearned(slot, talent) || !CanApply(slot, originalSpell)
        Return False
    EndIf
    If Player.GetEquippedShout() == talent
        If ShoutInputDown() || Player.GetAnimationVariableBool("IsShouting") || (manualShout == talent && Utility.GetCurrentRealTime() < manualUntil)
            Return False
        EndIf
    EndIf
    ; Only scan for ready area talents. Reuse a veto for the rest of this tick.
    If protectBystanders && AreaWarning(slot) != "" && (areaBlocked || HasNearbyBystander())
        areaBlocked = True
        rotationStatus = "Area talents held near bystanders"
        Return False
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
        recalled = False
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
    Bool wolf = InWolfForm()
    Int visited = 0
    waitFor = 0.65
    rotationStatus = "Watching native cooldowns"
    areaBlocked = False
    While visited < count && watching && token == generation
        Int slot = (nextSlot + visited) % count
        Shout talent = ReviewedTalents.GetAt(slot) as Shout
        If ((slot >= 18) == wolf) && !(slot == 17 && recalled) && talent && choices.Find(talent) >= 0 && IsLearned(slot, talent)
            Spell originalSpell = ReviewedSpells.GetAt(slot) as Spell
            If originalSpell && originalSpell == talent.GetNthSpell(0)
                Float remaining = -1.0
                If slot == 17 && talent == ForgottenStories(0x01EC77) && talent.GetNthRecoveryTime(0) == 0.0
                    ; The native recall has no timer to reserve. Keep the latch
                    ; through reloads and reset it only on leaving combat.
                    If CanCommit(slot, token, talent, originalSpell)
                        recalled = True
                        originalSpell.Cast(Player, Player)
                        remaining = 0.0
                    EndIf
                ElseIf !originalSpell.IsHostile() || slot == 6 || slot == 7 || slot == 18
                    remaining = bridge.ETR_TryActivate(Self, slot, token, talent, originalSpell)
                EndIf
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
    talentOptions = New Int[32]
    SetCursorFillMode(TOP_TO_BOTTOM)
    enabledOption = AddToggleOption("Enable automation", enabled)
    AddTextOption("Status", rotationStatus, OPTION_FLAG_DISABLED)
    AddTextOption("Emergency disable", "F10", OPTION_FLAG_DISABLED)
    sneakOption = AddToggleOption("Pause while sneaking", pauseSneaking)
    drawnOption = AddToggleOption("Require weapons drawn", requireDrawn)
    protectOption = AddToggleOption("Protect nearby friendlies", protectBystanders)
    radiusOption = AddSliderOption("Friendly check radius", checkRadius, "{0} units")
    delayOption = AddSliderOption("Combat start delay", entryDelay, "{1} s")
    clearOption = AddTextOption("Clear selection", "Clear")
    resetOption = AddTextOption("Reset settings and selection", "Reset")
    SetCursorPosition(1)
    Int regular = ShowTalentGroup(False, "Learned combat talents")
    Int dangerous = ShowTalentGroup(True, "Dangerous - Area Effects")
    If regular + dangerous == 0
        AddTextOption("No eligible learned talents", "", OPTION_FLAG_DISABLED)
    EndIf
EndEvent

; A warning also determines the group. Keep the original catalog index for
; each toggle so display order never changes selection or rotation order.
String Function AreaWarning(Int slot)
    If slot == 6 ; Shock Nova
        Return "Shock Nova staggers nearby targets and calls down lightning. Bystanders may be hit."
    ElseIf slot == 7 ; Archaic Might
        Return "A physical shockwave staggers nearby targets and deals extra damage to staggered enemies. Bystanders may be hit."
    ElseIf slot == 9 ; Flash Powder
        Return "Blinds nearby enemies so you can escape. You cannot attack them while they are blinded."
    ElseIf slot == 12 ; Fire Arrow
        Return "Automatically equips explosive arrows when using a bow. Watch for bystanders near the impact."
    ElseIf slot == 18 ; Call of the Hunt
        Return "In wolf form, your howl deals damage around you. Use caution near bystanders."
    ElseIf slot == 19 ; Detoxification
        Return "In wolf form, releases a damaging poison cloud around you and can consume active chymica."
    EndIf
    Return ""
EndFunction

Int Function ShowTalentGroup(Bool dangerous, String heading)
    Int i = 0
    Int shown = 0
    Int count = ReviewedTalents.GetSize()
    While i < count
        If (AreaWarning(i) != "") == dangerous
            talentOptions[i] = -1
            Shout talent = ReviewedTalents.GetAt(i) as Shout
            If IsLearned(i, talent)
                If shown == 0
                    AddHeaderOption(heading)
                EndIf
                talentOptions[i] = AddToggleOption(talent.GetName(), choices.Find(talent) >= 0)
                shown += 1
            EndIf
        EndIf
        i += 1
    EndWhile
    Return shown
EndFunction

Event OnOptionHighlight(Int option)
    If option == protectOption || option == radiusOption
        SetInfoText("Skip dangerous talents when living allies or neutral actors are within this distance of you. Checks only at activation. Fire Arrow impacts and lingering effects can still hit bystanders.")
        Return
    EndIf
    Int slot = talentOptions.Find(option)
    If slot == 5 ; Well of Life
        SetInfoText("Protects you from a lethal blow while active. Reviving pushes nearby actors back and switches to third person.")
    ElseIf slot >= 0
        String warning = AreaWarning(slot)
        If warning != ""
            If protectBystanders
                SetInfoText(warning + " Checks around you only at activation.")
            Else
                SetInfoText(warning + " Friendly check is off.")
            EndIf
        EndIf
    EndIf
EndEvent

Event OnOptionSelect(Int option)
    If option == enabledOption
        enabled = !enabled
    ElseIf option == sneakOption
        pauseSneaking = !pauseSneaking
    ElseIf option == drawnOption
        requireDrawn = !requireDrawn
    ElseIf option == protectOption
        protectBystanders = !protectBystanders
    ElseIf option == clearOption || option == resetOption
        choices = New Shout[32]
        If option == resetOption
            enabled = False
            pauseSneaking = True
            requireDrawn = True
            protectBystanders = True
            checkRadius = 2400.0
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
                If slot == 13 || slot == 14
                    Int other = choices.Find(ReviewedTalents.GetAt(27 - slot) as Shout)
                    If other >= 0
                        choices[other] = None
                    EndIf
                EndIf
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
    ElseIf option == radiusOption
        SetSliderDialogStartValue(checkRadius)
        SetSliderDialogDefaultValue(2400.0)
        SetSliderDialogRange(600.0, 3600.0)
        SetSliderDialogInterval(100.0)
    EndIf
EndEvent

Event OnOptionSliderAccept(Int option, Float value)
    If option == delayOption
        entryDelay = value
        generation += 1
        SetSliderOptionValue(option, value, "{1} s")
    ElseIf option == radiusOption
        checkRadius = value
        generation += 1
        SetSliderOptionValue(option, value, "{0} units")
    EndIf
EndEvent
