Scriptname EER_PlayerAlias extends ReferenceAlias

FormList Property EncounterActors Auto
FormList Property EncounterBases Auto
float LastSweep = -1.0
Cell LastCell

Event OnInit()
    RegisterForSingleUpdate(5.0)
EndEvent

Event OnPlayerLoadGame()
    LastSweep = -1.0
    UnregisterForUpdate()
    RegisterForSingleUpdate(5.0)
EndEvent

Event OnUpdate()
    Actor player = GetActorReference()
    if player
        Cell current = player.GetParentCell()
        float now = Utility.GetCurrentGameTime() * 24.0
        if current && current.IsAttached() && (current != LastCell || now >= LastSweep + 1.0 || now < LastSweep)
            GotoState("Sweeping")
            LastCell = current
            LastSweep = now
            if current.IsInterior()
                CheckCell(current, current, player)
            else
                Cell[] nearby = PO3_SKSEFunctions.GetAttachedCells()
                int index = 0
                while index < nearby.Length && player.GetParentCell() == current
                    Cell exterior = nearby[index]
                    if exterior && !exterior.IsInterior() && exterior != current
                        CheckCell(exterior, current, player)
                    endif
                    index += 1
                endwhile
                CheckCell(current, current, player)
            endif
            GotoState("")
        endif
    endif
    RegisterForSingleUpdate(5.0)
EndEvent

State Sweeping
    Event OnUpdate()
    EndEvent
EndState

Function CheckCell(Cell target, Cell playerCell, Actor player)
    if !target.IsAttached() || player.GetParentCell() != playerCell
        return
    endif

    int actorType = 62 ; ACHR, placed actor references
    int index = target.GetNumRefs(actorType)
    ; Iterate backwards in case Reset moves an actor into another cell.
    while index > 0 && player.GetParentCell() == playerCell && target.IsAttached()
        index -= 1
        Actor enemy = target.GetNthRef(index, actorType) as Actor
        if enemy && enemy.IsDead() && EncounterActors.HasForm(enemy) && !enemy.IsDisabled() && !enemy.IsDeleted()
            if PO3_SKSEFunctions.GetTimeDead(enemy) >= 124.0
                ResetEnemy(enemy, target, playerCell, player)
            endif
        endif
    endwhile
EndFunction

Function ResetEnemy(Actor enemy, Cell target, Cell playerCell, Actor player)
    ActorBase base = enemy.GetActorBase()
    if !base || !EncounterBases.HasForm(base) || base.IsUnique() || base.IsEssential() || base.IsProtected()
        return
    endif
    if enemy.GetNumReferenceAliases() > 0 || enemy.GetEnableParent()
        return
    endif
    if enemy.IsPlayerTeammate() || PO3_SKSEFunctions.GetCriticalStage(enemy) != 0
        return
    endif
    if player.GetParentCell() != playerCell || !target.IsAttached() || enemy.GetParentCell() != target || !enemy.IsDead() || enemy.IsDisabled()
        return
    endif

    enemy.Reset()
    ; Give the loaded ragdoll time to clear before correcting the actor's position.
    Utility.Wait(0.1)
    if !enemy.IsDead() && !enemy.IsDisabled()
        enemy.MoveToMyEditorLocation()
    endif
EndFunction
