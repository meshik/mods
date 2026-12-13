.info
  .source "NA_ConfigMenu.psc"
  .modifyTime 0
  .compileTime 1796529182
  .user "NaturalAthletics"
  .computer "OfflineBuilder"
.endInfo
.userFlagsRef
.endUserFlagsRef
.objectTable
  .object NA_ConfigMenu MCM_ConfigBase
    .userFlags 0
    .docString ""
    .autoState 
    .variableTable
      .variable ::State String
        .userFlags 0
        .initialValue ""
      .endVariable
      .variable ::Baseline_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Maximum_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Land_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Swim_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Breath_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Earned_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Milestones_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Distance_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Next_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Remaining_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Progress_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::BaseStamina_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::AppliedTraining_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::TrainingStatus_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
      .variable ::Jump_var String
        .userFlags 0
        .initialValue "Unavailable"
      .endVariable
    .endVariableTable
    .propertyTable
      .property Baseline String auto
        .userFlags 0
        .docString ""
        .autoVar ::Baseline_var
      .endProperty
      .property Maximum String auto
        .userFlags 0
        .docString ""
        .autoVar ::Maximum_var
      .endProperty
      .property Land String auto
        .userFlags 0
        .docString ""
        .autoVar ::Land_var
      .endProperty
      .property Swim String auto
        .userFlags 0
        .docString ""
        .autoVar ::Swim_var
      .endProperty
      .property Breath String auto
        .userFlags 0
        .docString ""
        .autoVar ::Breath_var
      .endProperty
      .property Earned String auto
        .userFlags 0
        .docString ""
        .autoVar ::Earned_var
      .endProperty
      .property Milestones String auto
        .userFlags 0
        .docString ""
        .autoVar ::Milestones_var
      .endProperty
      .property Distance String auto
        .userFlags 0
        .docString ""
        .autoVar ::Distance_var
      .endProperty
      .property Next String auto
        .userFlags 0
        .docString ""
        .autoVar ::Next_var
      .endProperty
      .property Remaining String auto
        .userFlags 0
        .docString ""
        .autoVar ::Remaining_var
      .endProperty
      .property Progress String auto
        .userFlags 0
        .docString ""
        .autoVar ::Progress_var
      .endProperty
      .property BaseStamina String auto
        .userFlags 0
        .docString ""
        .autoVar ::BaseStamina_var
      .endProperty
      .property AppliedTraining String auto
        .userFlags 0
        .docString ""
        .autoVar ::AppliedTraining_var
      .endProperty
      .property TrainingStatus String auto
        .userFlags 0
        .docString ""
        .autoVar ::TrainingStatus_var
      .endProperty
      .property Jump String auto
        .userFlags 0
        .docString ""
        .autoVar ::Jump_var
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
            .local controller NA_PlayerAlias
            .local b Bool
            .local v String
          .endLocalTable
          .code
            ASSIGN ::Jump_var "Unavailable"
            ASSIGN ::Baseline_var "Unavailable"
            ASSIGN ::Maximum_var "Unavailable"
            ASSIGN ::Land_var "Unavailable"
            ASSIGN ::Swim_var "Unavailable"
            ASSIGN ::Breath_var "Unavailable"
            ASSIGN ::Earned_var "Unavailable"
            ASSIGN ::Milestones_var "Unavailable"
            ASSIGN ::Distance_var "Unavailable"
            ASSIGN ::Next_var "Unavailable"
            ASSIGN ::Remaining_var "Unavailable"
            ASSIGN ::Progress_var "Unavailable"
            ASSIGN ::BaseStamina_var "Unavailable"
            ASSIGN ::AppliedTraining_var "Unavailable"
            ASSIGN ::TrainingStatus_var "Unavailable"
            CALLSTATIC Game GetFormFromFile form 2048 "NaturalAthletics.esp"
            CAST q form
            COMPAREEQ b q None
            JUMPT b label0
            CALLMETHOD GetAlias q aliasRef 0
            CAST controller aliasRef
            COMPAREEQ b controller None
            JUMPT b label0
            CALLMETHOD DashboardStat controller v 0
            ASSIGN ::Baseline_var v
            CALLMETHOD DashboardStat controller v 1
            ASSIGN ::Maximum_var v
            CALLMETHOD DashboardStat controller v 2
            ASSIGN ::Land_var v
            CALLMETHOD DashboardStat controller v 3
            ASSIGN ::Swim_var v
            CALLMETHOD DashboardStat controller v 4
            ASSIGN ::Breath_var v
            CALLMETHOD DashboardStat controller v 5
            ASSIGN ::Earned_var v
            CALLMETHOD DashboardStat controller v 6
            ASSIGN ::Milestones_var v
            CALLMETHOD DashboardStat controller v 7
            ASSIGN ::Distance_var v
            CALLMETHOD DashboardStat controller v 8
            ASSIGN ::Next_var v
            CALLMETHOD DashboardStat controller v 9
            ASSIGN ::Remaining_var v
            CALLMETHOD DashboardStat controller v 10
            ASSIGN ::Progress_var v
            CALLMETHOD DashboardStat controller v 11
            ASSIGN ::BaseStamina_var v
            CALLMETHOD DashboardStat controller v 12
            ASSIGN ::AppliedTraining_var v
            CALLMETHOD DashboardStat controller v 13
            ASSIGN ::TrainingStatus_var v
            CALLMETHOD DashboardStat controller v 14
            ASSIGN ::Jump_var v
            label0:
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
        .function ShowTrainingStats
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
