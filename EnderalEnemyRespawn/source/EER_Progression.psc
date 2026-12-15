Scriptname EER_Progression Hidden

Function Advance(Actor enemy, ActorBase base) Global
    if PapyrusUtil.GetVersion() < 48
        return
    endif

    int progress = StorageUtil.GetIntValue(enemy, "EER.Progression")
    int previousRank = progress % 16
    RemoveBonuses(enemy, previousRank, progress / 16)

    int rank = previousRank
    if rank < 15
        rank += 1
    endif
    int health = Math.Floor(enemy.GetBaseActorValue("Health") * rank * 0.05 + 0.5)
    if health > 1024
        health = 1024
    endif
    Spell damageAbility = RankAbility(rank)
    Spell healthAbility = HealthAbility(health)
    if !damageAbility || (health > 0 && !healthAbility)
        return
    endif

    if !enemy.AddSpell(damageAbility, false)
        return
    endif
    if healthAbility && !enemy.AddSpell(healthAbility, false)
        enemy.RemoveSpell(damageAbility)
        return
    endif
    StorageUtil.SetIntValue(enemy, "EER.Progression", rank + health * 16)
    if health > 0
        enemy.RestoreActorValue("Health", health as Float)
    endif
    AddLoot(enemy, base, rank)
EndFunction

Function RewardKill(Actor enemy, Actor killer) Global
    int progress = StorageUtil.GetIntValue(enemy, "EER.Progression")
    int rank = progress % 16
    if rank == 0 || !RemoveBonuses(enemy, rank, progress / 16)
        return
    endif

    _00E_EPOnDeath reward = enemy as _00E_EPOnDeath
    if !reward
        return
    endif
    ; Use the same credit rules as the attached Enderal kill XP script.
    bool earnsXP = !killer || reward.HasBlameSpell
    if killer && !earnsXP
        earnsXP = (reward.EPFaction && killer.GetFactionRank(reward.EPFaction) >= 0) || \
            (reward.BlameSpellKeyword && killer.HasEffectKeyword(reward.BlameSpellKeyword))
    endif
    if earnsXP
        int baseXP = reward.RewardExp
        if baseXP == 0
            baseXP = 50
        endif
        int bonus = Math.Floor(baseXP * rank * 0.05 + 0.5)
        if bonus > 0
            _00E_EPHandler.GiveEP(bonus)
        endif
    endif
EndFunction

Bool Function RemoveBonuses(Actor enemy, Int rank, Int health) Global
    Spell damageAbility = RankAbility(rank)
    Spell healthAbility = HealthAbility(health)
    if healthAbility
        enemy.RemoveSpell(healthAbility)
    endif
    ; Only the event that removes the rank ability can award bonus XP.
    return damageAbility && enemy.RemoveSpell(damageAbility)
EndFunction

Spell Function RankAbility(Int rank) Global
    if rank > 0
        return Game.GetFormFromFile(0x810 + rank, "Enderal Enemy Respawn.esp") as Spell
    endif
    return None
EndFunction

Spell Function HealthAbility(Int amount) Global
    if amount > 0
        return Game.GetFormFromFile(0x8FF + amount, "Enderal Enemy Respawn.esp") as Spell
    endif
    return None
EndFunction

Function AddLoot(Actor enemy, ActorBase base, Int rank) Global
    FormList groups = Game.GetFormFromFile(0x830, "Enderal Enemy Respawn.esp") as FormList
    if !groups
        return
    endif
    int count = groups.GetSize()
    int index = 0
    while index < count
        FormList rewardGroup = groups.GetAt(index) as FormList
        if rewardGroup && rewardGroup.HasForm(base)
            Form reward = rewardGroup.GetAt(0)
            int amount
            if reward && reward.GetFormID() == 15 ; Endralean pennies
                amount = rank
            else
                ; One item per five ranks, with a 20% step between guarantees.
                amount = rank / 5
                if rank % 5 > 0 && Utility.RandomInt(1, 5) <= rank % 5
                    amount += 1
                endif
            endif
            if reward && amount > 0
                enemy.AddItem(reward, amount, true)
            endif
            return
        endif
        index += 1
    endwhile
EndFunction
