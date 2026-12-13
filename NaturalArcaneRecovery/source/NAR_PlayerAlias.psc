Scriptname NAR_PlayerAlias extends ReferenceAlias
{Elapsed-game-time recovery with startup repair and verified fever writes.}
GlobalVariable Property Enabled Auto
GlobalVariable Property Status Auto
Perk memory
Spell blessing
Bool suppressed = False
Float lastDay = -1.0
Bool busy = False
Bool attempted = False
Float lastPoll = -1.0
Bool announced = False
Bool verifiedMemory = False
Float lastGain = 0.0
String eligibility = "Unknown"
Float reportDays = 0.0
Float reportGain = 0.0

Event OnInit()
    attempted = False
    busy = False
    lastPoll = -1.0
    announced = False
    UnregisterForUpdateGameTime()
    UnregisterForUpdate()
    RegisterForUpdate(10.0)
    RegisterForUpdateGameTime(1.0)
    UnregisterForSleep()
    RegisterForSleep()
EndEvent
Event OnPlayerLoadGame()
    attempted = False
    busy = False
    lastPoll = -1.0
    announced = False
    UnregisterForUpdateGameTime()
    UnregisterForUpdate()
    RegisterForUpdate(10.0)
    RegisterForUpdateGameTime(1.0)
    UnregisterForSleep()
    RegisterForSleep()
EndEvent
Event OnUpdate()
    Pulse()
EndEvent
Event OnUpdateGameTime()
    Pulse()
EndEvent
Event OnSleepStop(Bool abInterrupted)
    Pulse()
EndEvent
Function RepairStartup()
    If !busy
        UnregisterForUpdateGameTime()
        UnregisterForUpdate()
        RegisterForUpdate(10.0)
        RegisterForUpdateGameTime(1.0)
        UnregisterForSleep()
        RegisterForSleep()
    EndIf
EndFunction
Function Pulse()
    If busy
        Return
    EndIf
    busy = True
    Float now = Utility.GetCurrentGameTime()
    Bool initial = lastPoll < 0.0
    Float elapsed = now - lastPoll
    If initial || elapsed < 0.0 || elapsed >= 0.0415
        lastPoll = now
        If Enabled == None
            Enabled = Game.GetFormFromFile(0x801, "NaturalArcaneRecovery.esp") as GlobalVariable
        EndIf
        If Status == None
            Status = Game.GetFormFromFile(0x802, "NaturalArcaneRecovery.esp") as GlobalVariable
        EndIf
        If Enabled != None && Status != None
            If initial
                Debug.Notification("Natural Arcane Recovery v0.8: controller started.")
            EndIf
            Refresh()
            ReportBatch()
            If lastDay >= 0.0
                lastPoll = lastDay
            EndIf
            If initial
                Debug.Notification("Natural Arcane Recovery: " + DashboardStat(0))
            EndIf
        ElseIf initial
            Debug.Notification("Natural Arcane Recovery: settings globals missing.")
        EndIf
    EndIf
    busy = False
EndFunction

Function SetStatus(Float code)
    If Status.GetValue() != code
        Status.SetValue(code)
    EndIf
EndFunction

Bool Function ResolveForms()
    ; Exact local FormIDs verified against the supplied Enderal Skyrim.esm.
    blessing = Game.GetFormFromFile(0x141D97, "Skyrim.esm") as Spell
    memory = Game.GetFormFromFile(0xBEDCF, "Skyrim.esm") as Perk
    Return blessing != None && memory != None
EndFunction

Function Refresh()
    Actor p = Game.GetPlayer()
    If p == None
        Return
    EndIf
    Float now = Utility.GetCurrentGameTime()
    If p.IsDead()
        lastDay = now
        Return
    EndIf
    If !attempted || blessing == None || memory == None
        attempted = True
        ResolveForms()
    EndIf
    If blessing == None || memory == None
        eligibility = "Power or memory not identified"
        SetStatus(-1.0)
        lastDay = now
        Return
    EndIf
    Float prior = Status.GetValue()
    Bool known = p.HasSpell(blessing)
    Bool required = ReadSetting(0x809, 1.0, 0.0, 1.0) > 0.0
    Bool owns = False
    If memory != None
        owns = p.HasPerk(memory)
        If owns
            verifiedMemory = True
        ElseIf verifiedMemory || required
            suppressed = False
            verifiedMemory = False
        EndIf
    EndIf
    If Enabled.GetValue() <= 0.0
        eligibility = "Disabled"
        If suppressed
            If !known
                p.AddSpell(blessing, False)
                If !p.HasSpell(blessing)
                    SetStatus(-3.0)
                    lastDay = now
                    Return
                EndIf
            EndIf
            suppressed = False
        EndIf
        SetStatus(3.0)
        lastDay = now
        Return
    EndIf
    If owns
        eligibility = "Memory verified"
    ElseIf !required
        eligibility = "Memory requirement off"
    Else
        eligibility = "Not unlocked"
        If memory == None
            SetStatus(-5.0)
        Else
            SetStatus(2.0)
        EndIf
        lastDay = now
        Return
    EndIf
    If known
        p.RemoveSpell(blessing)
        If p.HasSpell(blessing)
            SetStatus(-2.0)
            lastDay = now
            Return
        EndIf
        suppressed = True
        SetStatus(1.0)
        Debug.Notification("Blessing of the Discipline is now passive.")
        lastDay = now
        Return
    EndIf
    SetStatus(1.0)
    If (prior != 1.0 && prior != -4.0) || lastDay < 0.0 || now < lastDay
        lastDay = now
        Return
    EndIf
    Float elapsed = now - lastDay
    If elapsed < 0.0415
        Return
    EndIf
    reportDays += elapsed
    lastDay = now
    Float fever = p.GetActorValue("LastFlattered")
    If fever >= 0.0 || fever <= -100.0
        Return
    EndIf
    Float amount = elapsed * DailyRate(p)
    If amount > -fever
        amount = -fever
    EndIf
    If amount <= 0.0
        Return
    EndIf
    p.ModActorValue("LastFlattered", amount)
    Float actual = p.GetActorValue("LastFlattered") - fever
    If actual <= 0.0
        lastGain = 0.0
        SetStatus(-4.0)
        If prior != -4.0
            Debug.Notification("Natural Arcane Recovery: fever write not confirmed.")
        EndIf
    Else
        lastGain = actual
        reportGain += actual
    EndIf
EndFunction

; New settings are separate globals, so the original alias fields remain intact.
Float Function ReadSetting(Int id, Float fallback, Float minimum, Float maximum)
    GlobalVariable g = Game.GetFormFromFile(id, "NaturalArcaneRecovery.esp") as GlobalVariable
    If g == None
        Return fallback
    EndIf
    Float v = g.GetValue()
    If v < minimum
        v = minimum
    ElseIf v > maximum
        v = maximum
    EndIf
    Return v
EndFunction

Float Function DailyRate(Actor p)
    Float daily = ReadSetting(0x803, 15.0, 0.0, 50.0)
    If daily <= 0.0 || p == None
        Return daily
    EndIf
    Float temp = ReadSetting(0x808, 0.0, 0.0, 1.0)
    Float total = 0.0
    Float rate
    Float base
    Float val
    Float extra
    rate = ReadSetting(0x805, 0.1, 0.0, 1.0)
    If rate > 0.0
        base = ReadSetting(0x804, 100.0, 0.0, 1000.0)
        If temp > 0.0
            val = p.GetActorValueMax("Magicka")
        Else
            val = p.GetBaseActorValue("Magicka")
        EndIf
        extra = val - base
        If extra > 0.0
            total += extra * rate
        EndIf
    EndIf
    rate = ReadSetting(0x806, 0.2, 0.0, 1.0)
    If rate > 0.0
        base = ReadSetting(0x80a, 15.0, 0.0, 100.0)
        If temp > 0.0
            val = p.GetActorValue("Alteration")
        Else
            val = p.GetBaseActorValue("Alteration")
        EndIf
        extra = val - base
        If extra > 0.0
            total += extra * rate
        EndIf
    EndIf
    rate = ReadSetting(0x807, 0.2, 0.0, 1.0)
    If rate > 0.0
        base = ReadSetting(0x80b, 15.0, 0.0, 100.0)
        If temp > 0.0
            val = p.GetActorValue("Restoration")
        Else
            val = p.GetBaseActorValue("Restoration")
        EndIf
        extra = val - base
        If extra > 0.0
            total += extra * rate
        EndIf
    EndIf
    Return daily * (1.0 + total / 100.0)
EndFunction

; Dashboard only. Uses the same base/current values and settings as DailyRate.
String Function DashboardStat(Int id)
    Actor p = Game.GetPlayer()
    If p == None
        Return "Unavailable"
    EndIf
    If id == 0
        If Enabled == None || Status == None
            Return "Initializing"
        EndIf
        If Enabled.GetValue() <= 0.0
            Return "Disabled"
        EndIf
        Float code = Status.GetValue()
        If code == 1.0
            Return "Active"
        ElseIf code == 2.0
            Return "Memory required"
        ElseIf code == 3.0
            Return "Disabled"
        ElseIf code == 4.0
            Return "Power missing"
        ElseIf code == -1.0
            Return "Form lookup failed"
        ElseIf code == -2.0
            Return "Power removal failed"
        ElseIf code == -3.0
            Return "Power restore failed"
        ElseIf code == -4.0
            Return "Fever write unconfirmed"
        ElseIf code == -5.0
            Return "Memory or power ownership not verified"
        EndIf
        Return "Initializing"
    ElseIf id == 1
        Float fever = -p.GetActorValue("LastFlattered")
        If fever < 0.0
            fever = 0.0
        EndIf
        Return (CompactNumber(fever)) + "%"
    ElseIf id >= 2 && id <= 8
        Float temp = ReadSetting(0x808, 0.0, 0.0, 1.0)
        Float total = 0.0
        Float v
        Float extra
        If id == 2 || id == 5 || id == 8
            If temp > 0.0
                v = p.GetActorValueMax("Magicka")
            Else
                v = p.GetBaseActorValue("Magicka")
            EndIf
            If id == 2
                Return CompactNumber(v)
            EndIf
            extra = v - ReadSetting(0x804, 100.0, 0.0, 1000.0)
            If extra < 0.0
                extra = 0.0
            EndIf
            extra *= ReadSetting(0x805, 0.1, 0.0, 1.0)
            If id == 5
                Return (CompactNumber(extra)) + "%"
            EndIf
            total += extra
        EndIf
        If id == 3 || id == 6 || id == 8
            If temp > 0.0
                v = p.GetActorValue("Alteration")
            Else
                v = p.GetBaseActorValue("Alteration")
            EndIf
            If id == 3
                Return CompactNumber(v)
            EndIf
            extra = v - ReadSetting(0x80a, 15.0, 0.0, 100.0)
            If extra < 0.0
                extra = 0.0
            EndIf
            extra *= ReadSetting(0x806, 0.2, 0.0, 1.0)
            If id == 6
                Return (CompactNumber(extra)) + "%"
            EndIf
            total += extra
        EndIf
        If id == 4 || id == 7 || id == 8
            If temp > 0.0
                v = p.GetActorValue("Restoration")
            Else
                v = p.GetBaseActorValue("Restoration")
            EndIf
            If id == 4
                Return CompactNumber(v)
            EndIf
            extra = v - ReadSetting(0x80b, 15.0, 0.0, 100.0)
            If extra < 0.0
                extra = 0.0
            EndIf
            extra *= ReadSetting(0x807, 0.2, 0.0, 1.0)
            If id == 7
                Return (CompactNumber(extra)) + "%"
            EndIf
            total += extra
        EndIf
        Return (CompactNumber(total)) + "%"
    ElseIf id == 9
        Return CompactNumber(DailyRate(p))
    ElseIf id == 10
        Return CompactNumber((DailyRate(p) / 24.0))
    ElseIf id == 11
        Return CompactNumber((DailyRate(p) / 3.0))
    ElseIf id == 12
        Return eligibility
    ElseIf id == 13
        Return CompactNumber(lastGain)
    EndIf
    Return "Unavailable"
EndFunction

; Display only; the distributed PEX inlines this calculation.
String Function CompactNumber(Float value)
    Bool negative = value < 0.0
    If negative
        value = -value
    EndIf
    Int rounded = (value * 100.0 + 0.5) as Int
    Int fraction = rounded % 100
    String result = (rounded / 100) as String
    If fraction > 0
        If fraction % 10 == 0
            result += "." + ((fraction / 10) as String)
        ElseIf fraction < 10
            result += ".0" + (fraction as String)
        Else
            result += "." + (fraction as String)
        EndIf
    EndIf
    If negative && rounded > 0
        result = "-" + result
    EndIf
    Return result
EndFunction

; Reporting only: no changes to actor values or recovery timing.
Function ReportBatch()
    If reportDays < 0.249
        Return
    EndIf
    Float value = reportGain
    reportDays = 0.0
    reportGain = 0.0
    If value > 0.0
        Debug.Notification("Natural Arcane Recovery: fever reduced by " + CompactNumber(value) + " points (combined).")
    EndIf
EndFunction
