Scriptname EER_PlayerAlias extends ReferenceAlias

FormList Property EncounterActors Auto
FormList Property EncounterBases Auto
float LastSweep = -1.0
Cell LastCell
float NextDue = -1.0

Event OnInit()
    StartController()
EndEvent

Event OnPlayerLoadGame()
    StartController()
EndEvent

Function StartController()
    PO3_Events_Alias.RegisterForActorKilled(self)
    RegisterForSleep()
    RegisterForMenu("Sleep/Wait Menu")
    RegisterForMenu("ContainerMenu")
    Debug.Trace("[EER] 0.4.0 started, placements=" + EncounterActors.GetSize() + ", bases=" + EncounterBases.GetSize())
    RequestSweep()
EndFunction

Function RequestSweep()
    ; Coalesce sleep, menu close and load into a single unpaused update.
    LastSweep = -1.0
    UnregisterForUpdate()
    RegisterForSingleUpdate(1.0)
EndFunction

Event OnSleepStop(bool interrupted)
    RequestSweep()
EndEvent

Event OnMenuClose(string menuName)
    if menuName == "Sleep/Wait Menu"
        RequestSweep()
    endif
EndEvent

Event OnMenuOpen(string menuName)
    if menuName == "ContainerMenu"
        Actor body = PO3_SKSEFunctions.GetMenuContainer() as Actor
        if body && body.IsDead()
            ReportBody(body)
        endif
    endif
EndEvent

Event OnActorKilled(Actor victim, Actor killer)
    if victim && EncounterActors.HasForm(victim)
        ; The kill event can arrive before the death animation finishes.
        float death = Utility.GetCurrentGameTime() * 24.0
        StorageUtil.SetFloatValue(victim, "EER.DeathHour", death)
        Debug.Trace("[EER] Killed " + victim + ", due at hour " + (death + 124.0))
        if victim.IsDead()
            EER_Progression.RewardKill(victim, killer)
        endif
    endif
EndEvent

Event OnUpdate()
    Actor player = GetActorReference()
    if player
        Cell current = player.GetParentCell()
        float now = Utility.GetCurrentGameTime() * 24.0
        bool due = NextDue > 0.0 && now >= NextDue
        if current && current.IsAttached() && (current != LastCell || now >= LastSweep + 1.0 || now < LastSweep || due)
            GotoState("Sweeping")
            bool report = LastSweep < 0.0 || due
            LastCell = current
            LastSweep = now
            NextDue = -1.0
            ; Always finish the player's cell first, even outdoors.
            int found = CheckCell(current, current, player, now)
            if !current.IsInterior()
                Cell[] nearby = PO3_SKSEFunctions.GetAttachedCells()
                int index = 0
                while index < nearby.Length && player.GetParentCell() == current
                    Cell exterior = nearby[index]
                    if exterior && !exterior.IsInterior() && exterior != current
                        found += CheckCell(exterior, current, player, now)
                    endif
                    index += 1
                endwhile
            endif
            if report
                Debug.Trace("[EER] Checked " + current + " and attached area at hour " + now + ", listed bodies=" + found + ", next due=" + NextDue)
            endif
            GotoState("")
        endif
    endif
    RegisterForSingleUpdate(5.0)
EndEvent

State Sweeping
    Event OnUpdate()
        ; The running sweep owns the timer. RequestSweep invalidates LastSweep.
    EndEvent
EndState

Int Function CheckCell(Cell target, Cell playerCell, Actor player, float now)
    if !target.IsAttached() || player.GetParentCell() != playerCell
        return 0
    endif

    int found = 0
    ; SKSE filters on the reference's base form. Enderal places NPC_ bases.
    int npcBaseType = 43 ; NPC_, not ACHR
    int index = target.GetNumRefs(npcBaseType)
    ; Iterate backwards in case Reset moves an actor into another cell.
    while index > 0 && player.GetParentCell() == playerCell && target.IsAttached()
        index -= 1
        Actor enemy = target.GetNthRef(index, npcBaseType) as Actor
        if enemy
            if enemy.IsDead()
                if EncounterActors.HasForm(enemy) && !enemy.IsDisabled() && !enemy.IsDeleted()
                    found += 1
                    CheckBody(enemy, target, playerCell, player, now)
                endif
            elseif StorageUtil.HasFloatValue(enemy, "EER.DeathHour") && !enemy.IsDead()
                ; Also forget timers after native respawns or external revivals.
                StorageUtil.UnsetFloatValue(enemy, "EER.DeathHour")
            endif
        endif
    endwhile
    return found
EndFunction

Float Function DueHour(Actor enemy, float now)
    float death = StorageUtil.GetFloatValue(enemy, "EER.DeathHour", -1.0)
    if death < 0.0 || death > now || now >= death + 124.0
        ; Import existing saves. The extender returns days, or zero when
        ; the actor's AI process no longer has its death timestamp.
        float nativeHour = PO3_SKSEFunctions.GetTimeOfDeath(enemy) * 24.0
        if death < 0.0 || death > now
            death = nativeHour
            if death <= 0.0 || death > now
                death = now
                Debug.Trace("[EER] No death time, starting at first sight for " + enemy)
            endif
            StorageUtil.SetFloatValue(enemy, "EER.DeathHour", death)
        elseif nativeHour > death + 1.0 && nativeHour <= now
            ; A native revival and second death can both occur out of view.
            ; Allow for the game's whole-hour timestamp on the same kill.
            death = nativeHour
            StorageUtil.SetFloatValue(enemy, "EER.DeathHour", death)
        endif
    endif
    return death + 124.0
EndFunction

String Function BlockReason(Actor enemy, ActorBase base)
    if !base || !EncounterBases.HasForm(base) || base.IsUnique() || base.IsEssential() || base.IsProtected()
        return "excluded or protected base"
    endif
    if enemy.GetNumReferenceAliases() > 0
        return "active quest alias"
    endif
    if enemy.GetEnableParent()
        return "linked enable parent"
    endif
    if enemy.IsPlayerTeammate()
        return "player teammate"
    endif
    if PO3_SKSEFunctions.GetCriticalStage(enemy) != 0
        return "ash or disintegration stage"
    endif
    return ""
EndFunction

Function ReportBody(Actor enemy)
    string status = "excluded placement"
    if EncounterActors.HasForm(enemy) && !enemy.IsDisabled() && !enemy.IsDeleted()
        status = BlockReason(enemy, enemy.GetActorBase())
        if status == ""
            float now = Utility.GetCurrentGameTime() * 24.0
            int hours = Math.Ceiling(DueHour(enemy, now) - now)
            if hours > 0
                status = "respawn in " + hours + " game hours (rounded up)"
            else
                status = "due on next check"
                RequestSweep()
            endif
        endif
    endif
    string line = "[EER] " + enemy.GetDisplayName() + " - " + status
    MiscUtil.PrintConsole(line)
    Debug.Trace(line + " " + enemy)
EndFunction

Function CheckBody(Actor enemy, Cell target, Cell playerCell, Actor player, float now)
    float due = DueHour(enemy, now)
    if due > now
        if NextDue < 0.0 || due < NextDue
            NextDue = due
        endif
        return
    endif

    ActorBase base = enemy.GetActorBase()
    string reason = BlockReason(enemy, base)
    if reason != ""
        Debug.Trace("[EER] Skipping overdue " + enemy + " - " + reason)
        return
    endif
    if player.GetParentCell() != playerCell || !target.IsAttached() || enemy.GetParentCell() != target || !enemy.IsDead() || enemy.IsDisabled() || enemy.IsDeleted()
        return
    endif

    enemy.Reset()
    ; Give the loaded ragdoll time to clear before correcting the actor's position.
    Utility.Wait(0.1)
    if !enemy.IsDead() && !enemy.IsDisabled()
        StorageUtil.UnsetFloatValue(enemy, "EER.DeathHour")
        enemy.MoveToMyEditorLocation()
        EER_Progression.Advance(enemy, base)
        Debug.Trace("[EER] Respawned " + enemy + ", rank=" + (StorageUtil.GetIntValue(enemy, "EER.Progression") % 16))
    else
        Debug.Trace("[EER] Reset did not revive " + enemy, 1)
    endif
EndFunction
