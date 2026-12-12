
; Added to the matching Enderal cooldown effect, on the instance that owns
; CooldownShouts/CooldownTimes. Existing members and methods retain their layout.
Int Function ETR_BridgeVersion()
    Return 1
EndFunction

; Returns the observed remaining recovery when busy or cooling down; zero
; after a cast request; -1 when automation must defer; -2 on invalid state.
Float Function ETR_TryActivate(ETR_CombatMCM controller, Int slot, Int generation, Shout talent, Spell originalSpell)
    If ShoutEquipLocked || !Player || CooldownShouts.Length != 128 || CooldownTimes.Length != 128
        Return -1.0
    EndIf
    ; Never wait behind an equip event. Recheck on the next controller update.
    ShoutEquipLocked = True
    Float result = ETR_ActivateLocked(controller, slot, generation, talent, originalSpell)
    ShoutEquipLocked = False
    Return result
EndFunction

Float Function ETR_ActivateLocked(ETR_CombatMCM controller, Int slot, Int generation, Shout talent, Spell originalSpell)
    Shout equippedShout = Player.GetEquippedShout()
    If equippedShout && equippedShout != CurrentShout
        Return -1.0
    EndIf
    ; Native Enderal keeps the previous owner of the voice timer while the
    ; voice slot is empty. On a new equip it will save that owner's timer.
    Bool equipped = talent == CurrentShout
    Int index = -1
    Float remaining = 0.0
    If equipped
        remaining = Player.GetVoiceRecoveryTime()
    Else
        index = FindShoutIndex(talent)
        If index >= 0
            remaining = CooldownTimes[index] - GetTimeElapsed()
        EndIf
    EndIf
    If remaining > 0.0
        Return remaining
    EndIf

    ; Enderal writes the learned rank's recovery into word zero. The engine's
    ; initial voice timer multiplies it by the live ShoutRecoveryMult AV.
    Float recovery = talent.GetNthRecoveryTime(0) * Player.GetActorValue("ShoutRecoveryMult")
    If recovery <= 0.0 || recovery > 86400.0
        Return -2.0
    EndIf
    If !equipped && index < 0
        index = FindShoutOrNoneIndex(talent)
        If index < 0
            Return -2.0
        EndIf
    EndIf

    If !controller.CanCommit(slot, generation, talent, originalSpell) || Player.GetEquippedShout() != equippedShout
        Return -1.0
    EndIf
    If equipped
        ; The engine may have started a manual cast since the first read.
        If Player.GetVoiceRecoveryTime() > 0.0
            Return Player.GetVoiceRecoveryTime()
        EndIf
        Player.SetVoiceRecoveryTime(recovery)
    Else
        CooldownShouts[index] = talent
        CooldownTimes[index] = recovery + GetTimeElapsed()
    EndIf

    ; Cast is void. Commit once and issue one request. Never reset a native
    ; cooldown on a missing effect event, which could be a manual activation.
    originalSpell.Cast(Player, Player)
    If equipped
        RegisterNextUpdate()
    EndIf
    Return 0.0
EndFunction
