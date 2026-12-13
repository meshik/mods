Scriptname NAR_ConfigMenu extends MCM_ConfigBase
; Read-only snapshots; no gameplay timers.
String Property RecoveryStatus = "Unavailable" Auto
String Property Fever = "Unavailable" Auto
String Property Magicka = "Unavailable" Auto
String Property Mentalism = "Unavailable" Auto
String Property Light = "Unavailable" Auto
String Property MagBonus = "Unavailable" Auto
String Property MentalBonus = "Unavailable" Auto
String Property LightBonus = "Unavailable" Auto
String Property Bonus = "Unavailable" Auto
String Property Daily = "Unavailable" Auto
String Property Hourly = "Unavailable" Auto
String Property Sleep = "Unavailable" Auto
String Property Eligibility = "Unavailable" Auto
String Property LastGain = "Unavailable" Auto

Function RefreshStats()
    RecoveryStatus = "Unavailable"
    Fever = "Unavailable"
    Magicka = "Unavailable"
    Mentalism = "Unavailable"
    Light = "Unavailable"
    MagBonus = "Unavailable"
    MentalBonus = "Unavailable"
    LightBonus = "Unavailable"
    Bonus = "Unavailable"
    Daily = "Unavailable"
    Hourly = "Unavailable"
    Sleep = "Unavailable"
    Eligibility = "Unavailable"
    LastGain = "Unavailable"
    Quest q = Game.GetFormFromFile(0x800, "NaturalArcaneRecovery.esp") as Quest
    If q == None
        Return
    EndIf
    If !q.IsRunning()
        q.Start()
    EndIf
    NAR_PlayerAlias controller = q.GetAlias(0) as NAR_PlayerAlias
    If controller == None
        Return
    EndIf
    GlobalVariable g = Game.GetFormFromFile(0x802, "NaturalArcaneRecovery.esp") as GlobalVariable
    If g != None
        If g.GetValue() == 0.0
            controller.RepairStartup()
        EndIf
    EndIf
    RecoveryStatus = controller.DashboardStat(0)
    Fever = controller.DashboardStat(1)
    Magicka = controller.DashboardStat(2)
    Mentalism = controller.DashboardStat(3)
    Light = controller.DashboardStat(4)
    MagBonus = controller.DashboardStat(5)
    MentalBonus = controller.DashboardStat(6)
    LightBonus = controller.DashboardStat(7)
    Bonus = controller.DashboardStat(8)
    Daily = controller.DashboardStat(9)
    Hourly = controller.DashboardStat(10)
    Sleep = controller.DashboardStat(11)
    Eligibility = controller.DashboardStat(12)
    LastGain = controller.DashboardStat(13)
EndFunction

Event OnConfigOpen()
    RefreshStats()
    RefreshMenu()
EndEvent

Event OnPageSelect(String a_page)
    RefreshStats()
    RefreshMenu()
EndEvent

Event OnSettingChange(String a_ID)
    RefreshStats()
    RefreshMenu()
EndEvent

Function ShowRates()
    RefreshStats()
    RefreshMenu()
EndFunction
