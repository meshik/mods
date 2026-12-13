.info
  .source "NAR_ConfigMenu.psc"
  .modifyTime 0
  .compileTime 0
  .user "NaturalArcaneRecovery"
  .computer "OfflineBuilder"
.endInfo
.userFlagsRef
.endUserFlagsRef
.objectTable
  .object NAR_ConfigMenu MCM_ConfigBase
    .userFlags 0
    .docString ""
    .autoState 
    .variableTable
      .variable ::State String
        .userFlags 0
        .initialValue ""
      .endVariable
      .variable ::RecoveryStatus_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Fever_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Magicka_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Mentalism_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Light_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::MagBonus_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::MentalBonus_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::LightBonus_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Bonus_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Daily_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Hourly_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Sleep_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Eligibility_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::LastGain_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
    .endVariableTable
    .propertyTable
      .property RecoveryStatus String auto
        .userFlags 0
        .docString ""
        .autoVar ::RecoveryStatus_var
      .endProperty
      .property Fever String auto
        .userFlags 0
        .docString ""
        .autoVar ::Fever_var
      .endProperty
      .property Magicka String auto
        .userFlags 0
        .docString ""
        .autoVar ::Magicka_var
      .endProperty
      .property Mentalism String auto
        .userFlags 0
        .docString ""
        .autoVar ::Mentalism_var
      .endProperty
      .property Light String auto
        .userFlags 0
        .docString ""
        .autoVar ::Light_var
      .endProperty
      .property MagBonus String auto
        .userFlags 0
        .docString ""
        .autoVar ::MagBonus_var
      .endProperty
      .property MentalBonus String auto
        .userFlags 0
        .docString ""
        .autoVar ::MentalBonus_var
      .endProperty
      .property LightBonus String auto
        .userFlags 0
        .docString ""
        .autoVar ::LightBonus_var
      .endProperty
      .property Bonus String auto
        .userFlags 0
        .docString ""
        .autoVar ::Bonus_var
      .endProperty
      .property Daily String auto
        .userFlags 0
        .docString ""
        .autoVar ::Daily_var
      .endProperty
      .property Hourly String auto
        .userFlags 0
        .docString ""
        .autoVar ::Hourly_var
      .endProperty
      .property Sleep String auto
        .userFlags 0
        .docString ""
        .autoVar ::Sleep_var
      .endProperty
      .property Eligibility String auto
        .userFlags 0
        .docString ""
        .autoVar ::Eligibility_var
      .endProperty
      .property LastGain String auto
        .userFlags 0
        .docString ""
        .autoVar ::LastGain_var
      .endProperty
    .endPropertyTable
    .stateTable
      .state
        .function GetState
          .userFlags 0
          .docString ""
          .return String
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            RETURN ::State
          .endCode
        .endFunction
        .function GotoState
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param newState String
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            CALLMETHOD onEndState self ::NoneVar
            ASSIGN ::State newState
            CALLMETHOD onBeginState self ::NoneVar
            RETURN None
          .endCode
        .endFunction
        .function RefreshStats
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local form Form
            .local q Quest
            .local aliasRef Alias
            .local controller NAR_PlayerAlias
            .local b Bool
            .local v String
            .local code Float
            .local g GlobalVariable
          .endLocalTable
          .code
            ASSIGN ::RecoveryStatus_var "Unavailable"
            ASSIGN ::Fever_var "Unavailable"
            ASSIGN ::Magicka_var "Unavailable"
            ASSIGN ::Mentalism_var "Unavailable"
            ASSIGN ::Light_var "Unavailable"
            ASSIGN ::MagBonus_var "Unavailable"
            ASSIGN ::MentalBonus_var "Unavailable"
            ASSIGN ::LightBonus_var "Unavailable"
            ASSIGN ::Bonus_var "Unavailable"
            ASSIGN ::Daily_var "Unavailable"
            ASSIGN ::Hourly_var "Unavailable"
            ASSIGN ::Sleep_var "Unavailable"
            ASSIGN ::Eligibility_var "Unavailable"
            ASSIGN ::LastGain_var "Unavailable"
            CALLSTATIC Game GetFormFromFile form 2048 "NaturalArcaneRecovery.esp"
            CAST q form
            COMPAREEQ b q None
            JUMPT b label2
            CALLMETHOD IsRunning q b
            JUMPT b label0
            CALLMETHOD Start q b
            label0:
            CALLMETHOD GetAlias q aliasRef 0
            CAST controller aliasRef
            COMPAREEQ b controller None
            JUMPT b label2
            CALLSTATIC Game GetFormFromFile form 2050 "NaturalArcaneRecovery.esp"
            CAST g form
            COMPAREEQ b g None
            JUMPT b label1
            CALLMETHOD GetValue g code
            COMPAREEQ b code 0.0
            JUMPF b label1
            CALLMETHOD RepairStartup controller ::NoneVar
            label1:
            CALLMETHOD DashboardStat controller v 0
            ASSIGN ::RecoveryStatus_var v
            CALLMETHOD DashboardStat controller v 1
            ASSIGN ::Fever_var v
            CALLMETHOD DashboardStat controller v 2
            ASSIGN ::Magicka_var v
            CALLMETHOD DashboardStat controller v 3
            ASSIGN ::Mentalism_var v
            CALLMETHOD DashboardStat controller v 4
            ASSIGN ::Light_var v
            CALLMETHOD DashboardStat controller v 5
            ASSIGN ::MagBonus_var v
            CALLMETHOD DashboardStat controller v 6
            ASSIGN ::MentalBonus_var v
            CALLMETHOD DashboardStat controller v 7
            ASSIGN ::LightBonus_var v
            CALLMETHOD DashboardStat controller v 8
            ASSIGN ::Bonus_var v
            CALLMETHOD DashboardStat controller v 9
            ASSIGN ::Daily_var v
            CALLMETHOD DashboardStat controller v 10
            ASSIGN ::Hourly_var v
            CALLMETHOD DashboardStat controller v 11
            ASSIGN ::Sleep_var v
            CALLMETHOD DashboardStat controller v 12
            ASSIGN ::Eligibility_var v
            CALLMETHOD DashboardStat controller v 13
            ASSIGN ::LastGain_var v
            label2:
            RETURN None
          .endCode
        .endFunction
        .function OnConfigOpen
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            CALLMETHOD RefreshStats self ::NoneVar
            CALLMETHOD RefreshMenu self ::NoneVar
            RETURN None
          .endCode
        .endFunction
        .function OnPageSelect
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param a_page String
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            CALLMETHOD RefreshStats self ::NoneVar
            CALLMETHOD RefreshMenu self ::NoneVar
            RETURN None
          .endCode
        .endFunction
        .function OnSettingChange
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param a_ID String
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            CALLMETHOD RefreshStats self ::NoneVar
            CALLMETHOD RefreshMenu self ::NoneVar
            RETURN None
          .endCode
        .endFunction
        .function ShowRates
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            CALLMETHOD RefreshStats self ::NoneVar
            CALLMETHOD RefreshMenu self ::NoneVar
            RETURN None
          .endCode
        .endFunction
      .endState
    .endStateTable
  .endObject
.endObjectTable
