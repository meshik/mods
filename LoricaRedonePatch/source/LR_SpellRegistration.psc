Scriptname LR_SpellRegistration Hidden

Function AddEquipped(Actor player, AIX_UpkeepCompatibilityScript lorica) Global
    If !player || player != Game.GetPlayer() || !lorica || lorica.PlayerREF != player
        Return
    EndIf
    AIX_UpkeepPlayerScript upkeep = lorica.UpkeepScript
    If !upkeep || !upkeep.AIX_UpkeepOn || upkeep.AIX_UpkeepOn.GetValue() <= 0.0
        Return
    EndIf
    If SKSE.GetPluginVersion("powerofthree's Papyrus Extender") < 0
        Debug.Notification("Lorica: Papyrus Extender is required to add spells.")
        Return
    EndIf
    If StorageUtil.GetIntValue(None, "AddDebuffsFlag", 1) == 0
        Debug.Notification("Lorica: spell setup is still running. Try again shortly.")
        Return
    EndIf

    ; Both manual entry points use the same atomic, duplicate-free entry.
    If !TryLock(lorica)
        Debug.Notification("Lorica: spell setup is still running. Try again shortly.")
        Return
    EndIf
    RegisterHands(player, lorica)
    Unlock(lorica)
EndFunction

Bool Function TryLock(Quest owner) Global
    Return StorageUtil.FormListAdd(owner, "Lorica live spell registration", owner, False) >= 0
EndFunction

Function Unlock(Quest owner) Global
    StorageUtil.FormListRemove(owner, "Lorica live spell registration", owner, True)
EndFunction

Bool Function BeginDefinitionEdit(Quest owner) Global
    ; Only existing bulk commands may wait. The common path takes the
    ; lock on its first try. The player cannot start a second registration.
    Int attempts = 0
    While attempts < 20
        If TryLock(owner)
            Return True
        EndIf
        Utility.WaitMenuMode(0.1)
        attempts += 1
    EndWhile
    Debug.Trace("Lorica: skipped bulk helper edit because registration was busy.", 1)
    Return False
EndFunction

Function RegisterHands(Actor player, AIX_UpkeepCompatibilityScript lorica) Global
    String registry = "../Lorica Redone/SpellList"
    Spell left = player.GetEquippedSpell(0)
    Spell right = player.GetEquippedSpell(1)
    Int added = 0
    Bool alreadyRegistered = False
    Int hand = 0
    While hand < 2
        Spell candidate = left
        If hand == 1
            candidate = right
        EndIf
        If candidate && (hand == 0 || candidate != left)
            Int status = RegisterSpell(player, lorica, candidate, registry)
            If status == 1
                added += 1
            ElseIf status == 2
                alreadyRegistered = True
            ElseIf status == -1
                Debug.Notification("Lorica: " + candidate.GetName() + " is active or casting. Try after it ends.")
            ElseIf status == -2
                Debug.Notification("Lorica: could not prepare " + candidate.GetName() + ".")
            ElseIf status == -3
                Debug.Notification("Lorica: spell setup is still running. Try again shortly.")
            Else
                Debug.Notification("Lorica: " + candidate.GetName() + " is not eligible.")
            EndIf
        EndIf
        hand += 1
    EndWhile
    If !left && !right
        Debug.Notification("Lorica: equip a spell to add it.")
        Return
    EndIf
    If added > 0 || (alreadyRegistered && JsonUtil.IsPendingSave(registry))
        If !JsonUtil.Save(registry)
            Debug.Notification("Lorica: could not save the spell list. Try Add Spell again to retry the save.")
            Return
        EndIf
    EndIf
    If added > 0
        Debug.Notification("Lorica: prepared " + added + " equipped spell(s).")
    ElseIf alreadyRegistered
        Debug.Notification("Lorica: equipped spell already prepared.")
    EndIf
EndFunction

Int Function RegisterSpell(Actor player, AIX_UpkeepCompatibilityScript lorica, Spell candidate, String registry) Global
    String upkeep = "Upkeep Spells"
    If !player.HasSpell(candidate) || candidate.GetNumEffects() == 0 || JsonUtil.FormListHas(registry, "Spells Blacklisted from Lorica", candidate)
        Return 0
    EndIf
    FormList spellList = lorica.AIX_UpkeepSpellList
    FormList freeCastList = lorica.AIX_UpkeepAppliedList
    MagicEffect selfHelper = lorica.togglespellDamageMagickaDummy
    MagicEffect aimedHelper = lorica.togglespellDamageMagickaDummyAimed
    MagicEffect locationHelper = lorica.togglespellDamageMagickaDummyTargetLocation
    If !spellList || !freeCastList || !selfHelper || !aimedHelper || !locationHelper
        Return -2
    EndIf
    MagicEffect first = candidate.GetNthEffectMagicEffect(0)
    Int duration = candidate.GetNthEffectDuration(0)
    If !first || first.GetCastingType() != 1 || duration <= 0 || first == selfHelper || first == aimedHelper || first == locationHelper
        Return 0
    EndIf
    Int delivery = first.GetDeliveryType()
    MagicEffect desired = None
    If delivery == 0
        desired = selfHelper
    ElseIf delivery == 2
        desired = aimedHelper
    ElseIf delivery == 4
        desired = locationHelper
    Else
        Return 0
    EndIf

    Int index = candidate.GetNumEffects()
    Int matching = -1
    While index > 0
        index -= 1
        MagicEffect current = candidate.GetNthEffectMagicEffect(index)
        If current == selfHelper || current == aimedHelper || current == locationHelper
            If matching >= 0 || current != desired || candidate.GetNthEffectArea(index) != 0 || candidate.GetNthEffectDuration(index) != 84600
                ; Never remove or reprice existing helper definitions here.
                Return -2
            EndIf
            matching = index
        EndIf
    EndWhile

    String key = lorica.FormToString(candidate)
    Float previous = StorageUtil.GetFloatValue(None, key, -1.0)
    Bool listed = JsonUtil.FormListHas(registry, upkeep, candidate)
    If listed && matching >= 0 && previous >= 0.0
        If candidate.GetNthEffectMagnitude(matching) != previous
            Return -2
        EndIf
        Return 2
    EndIf
    If StorageUtil.FormListHas(None, "Spells Currently Applied", candidate) || PO3_SKSEFunctions.HasActiveSpell(player, candidate) || PO3_SKSEFunctions.IsCasting(player, candidate)
        Return -1
    EndIf
    If StorageUtil.GetIntValue(None, "AddDebuffsFlag", 1) == 0
        Return -3
    EndIf

    Float magicka
    If matching >= 0
        ; Reuse a verified helper if a previous registry write failed.
        magicka = candidate.GetNthEffectMagnitude(matching)
        If magicka < 0.0
            Return -2
        EndIf
        If previous >= 0.0 && previous != magicka
            Return -2
        EndIf
    ElseIf listed && previous >= 0.0
        ; A registered rank can already be in the zero-cost perk list.
        ; Restore its missing helper with its recorded price.
        magicka = previous
    Else
        magicka = CandidateCost(player, lorica.RitualSpellEffect, candidate, duration)
    EndIf
    If PO3_SKSEFunctions.HasActiveSpell(player, candidate) || PO3_SKSEFunctions.IsCasting(player, candidate)
        Return -1
    EndIf
    ; Write this rank's price before exposing its helper or whitelist entry.
    StorageUtil.SetFloatValue(None, key, magicka)
    If StorageUtil.GetFloatValue(None, key, -1.0) != magicka
        Return -2
    EndIf
    If matching < 0 && !AppendHelper(candidate, desired, magicka)
        If previous < 0.0
            StorageUtil.UnsetFloatValue(None, key)
        Else
            StorageUtil.SetFloatValue(None, key, previous)
        EndIf
        Return -2
    EndIf

    If !listed
        JsonUtil.FormListAdd(registry, upkeep, candidate, False)
        If !JsonUtil.FormListHas(registry, upkeep, candidate)
            ; Keep the verified helper and price available for a clean retry.
            ; Removing a native effect after insertion can break a live cast.
            Return -2
        EndIf
    EndIf
    spellList.AddForm(candidate)
    If StorageUtil.GetIntValue(None, "Sustained Magic Mode Toggle", 0) == 1
        freeCastList.AddForm(candidate)
    EndIf
    Return 1
EndFunction

Bool Function AppendHelper(Spell candidate, MagicEffect helper, Float magicka) Global
    Int oldCount = candidate.GetNumEffects()
    String[] conditions = New String[1]
    PO3_SKSEFunctions.AddMagicEffectToSpell(candidate, helper, magicka, 0, 84600, 0.0, conditions)
    Return candidate.GetNumEffects() == oldCount + 1 && candidate.GetNthEffectMagicEffect(oldCount) == helper && candidate.GetNthEffectMagnitude(oldCount) == magicka && candidate.GetNthEffectArea(oldCount) == 0 && candidate.GetNthEffectDuration(oldCount) == 84600
EndFunction

Float Function CandidateCost(Actor player, Keyword ritual, Spell candidate, Int duration) Global
    String multiplierKey = "Spell Debuff Cost Multiplier"
    If ritual && candidate.HasKeyword(ritual)
        multiplierKey = "Ritual Spell Debuff Cost Multiplier"
    EndIf
    Float cost = candidate.GetEffectiveMagickaCost(player) * StorageUtil.GetFloatValue(None, multiplierKey, 0.5)
    Float strength = MCM.GetModSettingFloat("Lorica Redone", "fDurationStrength:Optional")
    If strength > 0.0 && strength <= 1.0
        Float reference = MCM.GetModSettingFloat("Lorica Redone", "fDurationReference:Optional")
        If reference > 0.0 && duration > reference
            cost *= Math.Pow(reference / duration, strength)
        EndIf
    EndIf
    Int minimum = StorageUtil.GetIntValue(None, "Minimum Debuff Cost", 10)
    Int rounded = Math.Floor(cost)
    If rounded < minimum
        Return minimum
    EndIf
    Return rounded
EndFunction
