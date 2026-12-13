.info
  .source "NA_PlayerAlias.psc"
  .modifyTime 0
  .compileTime 1796529182
  .user "NaturalAthletics"
  .computer "OfflineBuilder"
.endInfo
.userFlagsRef
.endUserFlagsRef
.objectTable
  .object NA_PlayerAlias ReferenceAlias
    .userFlags 0
    .docString ""
    .autoState 
    .variableTable
      .variable ::State String
        .userFlags 0
        .initialValue ""
      .endVariable
      .variable forceRefresh Bool
        .userFlags 0
        .initialValue True
      .endVariable
      .variable automaticBaseline Float
        .userFlags 0
        .initialValue -1.0
      .endVariable
      .variable rateSetting GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable swimSetting GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable breathSetting GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable appliedSpeed Float
        .userFlags 0
        .initialValue -1.0
      .endVariable
      .variable breathLastRequest Float
        .userFlags 0
        .initialValue -1.0
      .endVariable
      .variable ::StartingStamina_var GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable ::Enabled_var GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable ::ResolvedBaseline_var GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable ::CurrentBonus_var GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable ::AthleticsAbility_var Spell
        .userFlags 0
        .initialValue None
      .endVariable
      .variable trainEnabled GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable trainDistance GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable trainReward GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable trainNotify GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable trainAbility Spell
        .userFlags 0
        .initialValue None
      .endVariable
      .variable sampleValid Bool
        .userFlags 0
        .initialValue False
      .endVariable
      .variable sampleWorld WorldSpace
        .userFlags 0
        .initialValue None
      .endVariable
      .variable sampleCell Cell
        .userFlags 0
        .initialValue None
      .endVariable
      .variable sampleX Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable sampleY Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable sampleZ Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable sampleTime Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable trainingTotal Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable trainingCredit Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable earnedStamina Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable trainingApplied Float
        .userFlags 0
        .initialValue -1.0
      .endVariable
      .variable incrementSetting GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable progressMigrated Bool
        .userFlags 0
        .initialValue False
      .endVariable
      .variable milestones Int
        .userFlags 0
        .initialValue 0
      .endVariable
      .variable trainingLegacyCleared Bool
        .userFlags 0
        .initialValue False
      .endVariable
      .variable trainingBaseApplied Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable trainingPending Bool
        .userFlags 0
        .initialValue False
      .endVariable
      .variable trainingPendingBefore Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable trainingPendingAfter Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable trainingPendingLedger Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable trainingPendingDelta Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable naWatchPhase Int
        .userFlags 0
        .initialValue 0
      .endVariable
      .variable naWatchFailures Int
        .userFlags 0
        .initialValue 0
      .endVariable
      .variable naLastPulse Float
        .userFlags 0
        .initialValue -1.0
      .endVariable
      .variable naWatchBusy Bool
        .userFlags 0
        .initialValue False
      .endVariable
      .variable naWatchStatus String
        .userFlags 0
        .initialValue "Starting"
      .endVariable
      .variable naLastAudit Float
        .userFlags 0
        .initialValue -1.0
      .endVariable
      .variable jumpRateSetting GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
    .endVariableTable
    .propertyTable
      .property StartingStamina GlobalVariable auto
        .userFlags 0
        .docString ""
        .autoVar ::StartingStamina_var
      .endProperty
      .property Enabled GlobalVariable auto
        .userFlags 0
        .docString ""
        .autoVar ::Enabled_var
      .endProperty
      .property ResolvedBaseline GlobalVariable auto
        .userFlags 0
        .docString ""
        .autoVar ::ResolvedBaseline_var
      .endProperty
      .property CurrentBonus GlobalVariable auto
        .userFlags 0
        .docString ""
        .autoVar ::CurrentBonus_var
      .endProperty
      .property AthleticsAbility Spell auto
        .userFlags 0
        .docString ""
        .autoVar ::AthleticsAbility_var
      .endProperty
    .endPropertyTable
    .stateTable
      .state
        .function OnInit
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            ASSIGN forceRefresh True
            ASSIGN naWatchPhase 0
            ASSIGN naWatchFailures 0
            ASSIGN naWatchBusy False
            ASSIGN naLastPulse -1.0
            ASSIGN naLastAudit -1.0
            ASSIGN naWatchStatus "Starting"
            ASSIGN breathLastRequest -1.0
            CALLMETHOD ResetTrainingSample self ::NoneVar
            CALLMETHOD UnregisterForUpdate self ::NoneVar
            CALLMETHOD RegisterForSingleUpdate self ::NoneVar 1.0
            CALLMETHOD UnregisterForUpdateGameTime self ::NoneVar
            CALLMETHOD RegisterForSingleUpdateGameTime self ::NoneVar 1.0
            RETURN None
          .endCode
        .endFunction
        .function OnPlayerLoadGame
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            ASSIGN forceRefresh True
            ASSIGN naWatchPhase 0
            ASSIGN naWatchFailures 0
            ASSIGN naWatchBusy False
            ASSIGN naLastPulse -1.0
            ASSIGN naLastAudit -1.0
            ASSIGN naWatchStatus "Starting"
            ASSIGN breathLastRequest -1.0
            CALLMETHOD ResetTrainingSample self ::NoneVar
            CALLMETHOD UnregisterForUpdate self ::NoneVar
            CALLMETHOD RegisterForSingleUpdate self ::NoneVar 1.0
            CALLMETHOD UnregisterForUpdateGameTime self ::NoneVar
            CALLMETHOD RegisterForSingleUpdateGameTime self ::NoneVar 1.0
            RETURN None
          .endCode
        .endFunction
        .function OnRaceSwitchComplete
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            ASSIGN forceRefresh True
            ASSIGN naWatchPhase 0
            ASSIGN naWatchFailures 0
            ASSIGN naWatchBusy False
            ASSIGN naLastPulse -1.0
            ASSIGN naLastAudit -1.0
            ASSIGN naWatchStatus "Starting"
            ASSIGN breathLastRequest -1.0
            CALLMETHOD ResetTrainingSample self ::NoneVar
            CALLMETHOD UnregisterForUpdate self ::NoneVar
            CALLMETHOD RegisterForSingleUpdate self ::NoneVar 1.0
            CALLMETHOD UnregisterForUpdateGameTime self ::NoneVar
            CALLMETHOD RegisterForSingleUpdateGameTime self ::NoneVar 1.0
            RETURN None
          .endCode
        .endFunction
        .function OnUpdate
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            JUMPT naWatchBusy label0
            ASSIGN naWatchBusy True
            CALLSTATIC Utility GetCurrentRealTime naLastPulse
            CALLMETHOD Refresh self ::NoneVar
            CALLSTATIC Utility GetCurrentRealTime naLastPulse
            ASSIGN naWatchBusy False
            CALLMETHOD UnregisterForUpdate self ::NoneVar
            CALLMETHOD RegisterForSingleUpdate self ::NoneVar 2.0
            label0:
            RETURN None
          .endCode
        .endFunction
        .function ReadBaseline
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local p Actor
            .local ab ActorBase
            .local race Race
            .local editor String
            .local plugin String
            .local key String
            .local val Float
            .local ok Bool
          .endLocalTable
          .code
            ASSIGN automaticBaseline -1.0
            CALLSTATIC Game GetPlayer p
            CALLMETHOD GetActorBase p ab
            CALLMETHOD GetRace ab race
            COMPAREEQ ok race None
            JUMPT ok label0
            CALLSTATIC PO3_SKSEFunctions GetFormEditorID editor race
            CALLSTATIC PO3_SKSEFunctions GetFormModName plugin race False
            STRCAT key plugin "|"
            STRCAT key key editor
            CALLSTATIC JsonUtil GetFloatValue val "NaturalAthletics" key -1.0
            ASSIGN automaticBaseline val
            label0:
            RETURN None
          .endCode
        .endFunction
        .function Refresh
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local p Actor
            .local v Float
            .local base Float
            .local maxsta Float
            .local target Float
            .local old Float
            .local lastbase Float
            .local b Bool
            .local has Bool
            .local removed Bool
            .local added Bool
            .local rate Float
            .local form Form
            .local extra Float
            .local speed Float
            .local swimRate Float
            .local breathRate Float
            .local breathTarget Float
            .local ::retryNow Float
            .local ::retryDelta Float
            .local ::wanted Bool
            .local ::uncertain Bool
            .local ::defmag Float
            .local ::hasAfter Bool
            .local ::dispelled Bool
            .local ::ready Bool
            .local ::verb Bool
            .local ::verversion Int
            .local ::verbase MagicEffect
            .local ::verarr ActiveMagicEffect[]
            .local ::verfx ActiveMagicEffect
            .local ::vern Int
            .local ::ver0present Bool
            .local ::ver0known Bool
            .local ::ver0mag Float
            .local ::ver1present Bool
            .local ::ver1known Bool
            .local ::ver1mag Float
            .local ::watchSpeedEffect MagicEffect
            .local ::watchJumpEffect MagicEffect
            .local ::watchOK Bool
            .local ::watchInterval Float
            .local ::jumpRate Float
          .endLocalTable
          .code
            CALLSTATIC Game GetPlayer p
            COMPAREEQ b p None
            JUMPT b label62
            CALLMETHOD GetValue ::Enabled_var v
            CALLMETHOD RefreshTraining self ::NoneVar p v
            COMPAREGT b v 0.0
            JUMPT b label0
            ASSIGN target 0.0
            ASSIGN speed 0.0
            ASSIGN breathTarget 0.0
            JUMP label9
            label0:
            CALLMETHOD GetValue ::StartingStamina_var base
            COMPARELT b base 0.0
            JUMPF b label2
            CALLMETHOD ReadBaseline self ::NoneVar
            ASSIGN base automaticBaseline
            COMPARELT b base 0.0
            JUMPF b label1
            ASSIGN base 100.0
            CALLSTATIC Debug Notification ::NoneVar "Natural Athletics: using baseline 100. Adjust in MCM."
            label1:
            CALLMETHOD SetValue ::StartingStamina_var ::NoneVar base
            label2:
            CALLMETHOD GetValue ::ResolvedBaseline_var lastbase
            COMPAREEQ b lastbase base
            JUMPT b label3
            CALLMETHOD SetValue ::ResolvedBaseline_var ::NoneVar base
            label3:
            ASSIGN rate 0.2
            COMPAREEQ b rateSetting None
            JUMPF b label4
            CALLSTATIC Game GetFormFromFile form 2056 "NaturalAthletics.esp"
            CAST rateSetting form
            label4:
            COMPAREEQ b rateSetting None
            JUMPT b label6
            CALLMETHOD GetValue rateSetting rate
            COMPARELT b rate 0.0
            JUMPF b label5
            ASSIGN rate 0.0
            label5:
            COMPAREGT b rate 1.0
            JUMPF b label6
            ASSIGN rate 1.0
            label6:
            CALLMETHOD GetActorValueMax p maxsta "Stamina"
            FSUBTRACT extra maxsta base
            COMPARELT b extra 0.0
            JUMPF b label7
            ASSIGN extra 0.0
            label7:
            FMULTIPLY speed extra rate
            CALLMETHOD NAJumpRate self ::jumpRate
            FMULTIPLY target extra ::jumpRate
            CALLMETHOD ReadRate self swimRate 2058
            COMPAREEQ b swimRate rate
            JUMPT b label8
            CALLMETHOD IsSwimming p b
            JUMPF b label8
            FMULTIPLY speed extra swimRate
            label8:
            CALLMETHOD ReadRate self breathRate 2059
            FMULTIPLY breathTarget extra breathRate
            label9:
            CALLSTATIC Utility IsInMenuMode b
            JUMPT b label62
            CALLMETHOD IsDead p b
            JUMPT b label62
            CALLMETHOD Is3DLoaded p b
            JUMPF b label62
            CALLSTATIC Utility GetCurrentRealTime ::retryNow
            FSUBTRACT ::retryDelta ::retryNow trainingApplied
            JUMPT forceRefresh label12
            COMPARELT b trainingApplied 0.0
            JUMPT b label12
            COMPARELT b ::retryDelta 0.0
            JUMPT b label12
            COMPAREEQ b naWatchPhase 1
            JUMPT b label12
            COMPAREEQ b naWatchPhase 2
            JUMPF b label10
            COMPARELT b ::retryDelta 4.0
            JUMPT b label61
            JUMP label12
            label10:
            CAST ::watchInterval naWatchFailures
            FMULTIPLY ::watchInterval ::watchInterval 20.0
            FADD ::watchInterval ::watchInterval 10.0
            COMPAREGT b ::watchInterval 60.0
            JUMPF b label11
            ASSIGN ::watchInterval 60.0
            label11:
            COMPARELT b ::retryDelta ::watchInterval
            JUMPT b label61
            label12:
            ASSIGN trainingApplied ::retryNow
            COMPAREEQ b ::AthleticsAbility_var None
            JUMPF b label13
            CALLSTATIC Game GetFormFromFile form 2055 "NaturalAthletics.esp"
            CAST ::AthleticsAbility_var form
            label13:
            COMPAREEQ b ::AthleticsAbility_var None
            JUMPT b label49
            CALLMETHOD GetNumEffects ::AthleticsAbility_var ::vern
            COMPAREEQ b ::vern 2
            JUMPF b label49
            CALLMETHOD GetNthEffectMagicEffect ::AthleticsAbility_var ::watchSpeedEffect 0
            COMPAREEQ b ::watchSpeedEffect None
            JUMPT b label49
            CALLSTATIC Game GetFormFromFile form 2053 "NaturalAthletics.esp"
            COMPAREEQ b ::watchSpeedEffect form
            JUMPF b label49
            CALLMETHOD GetNthEffectMagicEffect ::AthleticsAbility_var ::watchJumpEffect 1
            COMPAREEQ b ::watchJumpEffect None
            JUMPT b label49
            CALLSTATIC Game GetFormFromFile form 2054 "NaturalAthletics.esp"
            COMPAREEQ b ::watchJumpEffect form
            JUMPF b label49
            CALLSTATIC SKSE GetPluginVersion ::verversion "powerofthree's Papyrus Extender"
            CALLMETHOD HasSpell p has ::AthleticsAbility_var
            CALLMETHOD NAEffectActive self ::ver0present p ::watchSpeedEffect ::verversion
            CALLMETHOD NAEffectActive self ::ver1present p ::watchJumpEffect ::verversion
            CALLMETHOD GetValue ::CurrentBonus_var old
            COMPAREGT ::wanted speed 0.0
            JUMPT ::wanted label14
            COMPAREGT ::wanted target 0.0
            label14:
            JUMPF ::wanted label45
            COMPAREEQ b naWatchPhase 2
            JUMPT b label36
            COMPAREEQ b naWatchPhase 1
            JUMPT b label30
            JUMPF has label31
            COMPAREGT b speed 0.0
            JUMPF b label15
            JUMPF ::ver0present label28
            label15:
            COMPAREGT b target 0.0
            JUMPF b label16
            JUMPF ::ver1present label28
            label16:
            FSUBTRACT ::retryDelta appliedSpeed speed
            COMPARELT b ::retryDelta -0.001
            JUMPT b label28
            COMPAREGT b ::retryDelta 0.001
            JUMPT b label28
            FSUBTRACT ::retryDelta old target
            COMPARELT b ::retryDelta -0.001
            JUMPT b label28
            COMPAREGT b ::retryDelta 0.001
            JUMPT b label28
            JUMPT forceRefresh label17
            FSUBTRACT ::retryDelta ::retryNow naLastAudit
            COMPARELT b ::retryDelta 0.0
            JUMPT b label17
            COMPARELT b naLastAudit 0.0
            JUMPT b label17
            COMPARELT b ::retryDelta 60.0
            JUMPT b label41
            label17:
            ASSIGN naLastAudit ::retryNow
            ASSIGN ::uncertain False
            COMPARELT b ::verversion 0
            JUMPT b label22
            JUMPF ::ver0present label19
            CALLMETHOD NAReadMagnitude self ::defmag p ::watchSpeedEffect
            COMPARELT b ::defmag 0.0
            JUMPF b label18
            ASSIGN ::uncertain True
            JUMP label19
            label18:
            FSUBTRACT ::retryDelta ::defmag speed
            COMPARELT b ::retryDelta -0.001
            JUMPT b label28
            COMPAREGT b ::retryDelta 0.001
            JUMPT b label28
            label19:
            JUMPF ::ver1present label21
            CALLMETHOD NAReadMagnitude self ::defmag p ::watchJumpEffect
            COMPARELT b ::defmag 0.0
            JUMPF b label20
            ASSIGN ::uncertain True
            JUMP label21
            label20:
            FSUBTRACT ::retryDelta ::defmag target
            COMPARELT b ::retryDelta -0.001
            JUMPT b label28
            COMPAREGT b ::retryDelta 0.001
            JUMPT b label28
            label21:
            JUMP label23
            label22:
            ASSIGN ::uncertain True
            label23:
            CALLMETHOD GetNthEffectMagnitude ::AthleticsAbility_var ::defmag 0
            FSUBTRACT ::retryDelta ::defmag speed
            COMPARELT b ::retryDelta -0.001
            JUMPT b label24
            COMPAREGT b ::retryDelta 0.001
            JUMPF b label25
            label24:
            JUMPT ::uncertain label28
            label25:
            CALLMETHOD GetNthEffectMagnitude ::AthleticsAbility_var ::defmag 1
            FSUBTRACT ::retryDelta ::defmag target
            COMPARELT b ::retryDelta -0.001
            JUMPT b label26
            COMPAREGT b ::retryDelta 0.001
            JUMPF b label27
            label26:
            JUMPT ::uncertain label28
            label27:
            CALLMETHOD NASetDefinition self ::watchOK speed target
            JUMPF ::watchOK label51
            JUMP label41
            label28:
            CALLMETHOD NASetDefinition self ::watchOK speed target
            JUMPF ::watchOK label51
            ASSIGN forceRefresh False
            ASSIGN naWatchPhase 1
            COMPAREEQ b naWatchStatus "Replacing"
            JUMPT b label29
            ASSIGN naWatchStatus "Replacing"
            CALLSTATIC Debug Trace ::NoneVar "Natural Athletics RC7: Replacing" 0
            label29:
            CALLMETHOD RemoveSpell p removed ::AthleticsAbility_var
            CALLMETHOD HasSpell p has ::AthleticsAbility_var
            JUMPT has label53
            JUMP label61
            label30:
            JUMPT has label53
            JUMPT ::ver0present label32
            JUMPT ::ver1present label32
            JUMP label34
            label31:
            JUMPT ::ver0present label32
            JUMPT ::ver1present label32
            JUMP label34
            label32:
            ASSIGN forceRefresh False
            COMPAREEQ b naWatchStatus "Clearing old effect"
            JUMPT b label33
            ASSIGN naWatchStatus "Clearing old effect"
            CALLSTATIC Debug Trace ::NoneVar "Natural Athletics RC7: Clearing old effect" 0
            label33:
            CALLMETHOD DispelSpell p removed ::AthleticsAbility_var
            COMPARELT b ::verversion 0
            JUMPT b label59
            COMPARELT b naWatchFailures 2
            JUMPT b label59
            CALLMETHOD NAClearOwnOrphans self ::NoneVar p ::watchSpeedEffect
            CALLMETHOD NAClearOwnOrphans self ::NoneVar p ::watchJumpEffect
            JUMP label59
            label34:
            ASSIGN forceRefresh False
            CALLMETHOD NASetDefinition self ::watchOK speed target
            JUMPF ::watchOK label51
            ASSIGN naWatchPhase 2
            COMPAREEQ b naWatchStatus "Applying"
            JUMPT b label35
            ASSIGN naWatchStatus "Applying"
            CALLSTATIC Debug Trace ::NoneVar "Natural Athletics RC7: Applying" 0
            label35:
            CALLMETHOD AddSpell p added ::AthleticsAbility_var False
            JUMP label61
            label36:
            JUMPF has label55
            ASSIGN ::uncertain False
            CALLMETHOD GetNthEffectMagnitude ::AthleticsAbility_var ::ver0mag 0
            COMPAREGT b ::ver0mag 0.0
            JUMPF b label37
            JUMPF ::ver0present label55
            label37:
            JUMPF ::ver0present label38
            COMPARELT b ::verversion 0
            JUMPT b label38
            CALLMETHOD NAReadMagnitude self ::defmag p ::watchSpeedEffect
            COMPARELT b ::defmag 0.0
            JUMPT b label38
            FSUBTRACT ::retryDelta ::defmag ::ver0mag
            COMPARELT b ::retryDelta -0.001
            JUMPT b label57
            COMPAREGT b ::retryDelta 0.001
            JUMPT b label57
            label38:
            CALLMETHOD GetNthEffectMagnitude ::AthleticsAbility_var ::ver1mag 1
            COMPAREGT b ::ver1mag 0.0
            JUMPF b label39
            JUMPF ::ver1present label55
            label39:
            JUMPF ::ver1present label40
            COMPARELT b ::verversion 0
            JUMPT b label40
            CALLMETHOD NAReadMagnitude self ::defmag p ::watchJumpEffect
            COMPARELT b ::defmag 0.0
            JUMPT b label40
            FSUBTRACT ::retryDelta ::defmag ::ver1mag
            COMPARELT b ::retryDelta -0.001
            JUMPT b label57
            COMPAREGT b ::retryDelta 0.001
            JUMPT b label57
            label40:
            ASSIGN naLastAudit ::retryNow
            ASSIGN appliedSpeed ::ver0mag
            CALLMETHOD SetValue ::CurrentBonus_var ::NoneVar ::ver1mag
            JUMP label41
            label41:
            ASSIGN naWatchPhase 0
            ASSIGN naWatchFailures 0
            ASSIGN forceRefresh False
            COMPARELT b ::verversion 0
            JUMPT b label43
            COMPAREEQ b naWatchStatus "Active"
            JUMPT b label42
            ASSIGN naWatchStatus "Active"
            CALLSTATIC Debug Trace ::NoneVar "Natural Athletics RC7: Active" 0
            label42:
            JUMP label61
            label43:
            COMPAREEQ b naWatchStatus "Extender unavailable"
            JUMPT b label44
            ASSIGN naWatchStatus "Extender unavailable"
            CALLSTATIC Debug Trace ::NoneVar "Natural Athletics RC7: Extender unavailable" 0
            label44:
            JUMP label61
            label45:
            ASSIGN forceRefresh False
            JUMPT has label48
            JUMPT ::ver0present label32
            JUMPT ::ver1present label32
            ASSIGN naWatchPhase 0
            ASSIGN naWatchFailures 0
            ASSIGN appliedSpeed 0.0
            COMPAREEQ b old 0.0
            JUMPT b label46
            CALLMETHOD SetValue ::CurrentBonus_var ::NoneVar 0.0
            label46:
            COMPAREEQ b naWatchStatus "Off / zero target"
            JUMPT b label47
            ASSIGN naWatchStatus "Off / zero target"
            CALLSTATIC Debug Trace ::NoneVar "Natural Athletics RC7: Off / zero target" 0
            label47:
            JUMP label61
            label48:
            ASSIGN naWatchPhase 1
            CALLMETHOD RemoveSpell p removed ::AthleticsAbility_var
            CALLMETHOD HasSpell p has ::AthleticsAbility_var
            JUMPT has label53
            JUMP label61
            label49:
            COMPAREEQ b naWatchStatus "Binding invalid"
            JUMPT b label50
            ASSIGN naWatchStatus "Binding invalid"
            CALLSTATIC Debug Trace ::NoneVar "Natural Athletics RC7: Binding invalid" 0
            label50:
            JUMP label59
            label51:
            COMPAREEQ b naWatchStatus "Definition write failed"
            JUMPT b label52
            ASSIGN naWatchStatus "Definition write failed"
            CALLSTATIC Debug Trace ::NoneVar "Natural Athletics RC7: Definition write failed" 0
            label52:
            JUMP label59
            label53:
            COMPAREEQ b naWatchStatus "Removal failed"
            JUMPT b label54
            ASSIGN naWatchStatus "Removal failed"
            CALLSTATIC Debug Trace ::NoneVar "Natural Athletics RC7: Removal failed" 0
            label54:
            JUMP label59
            label55:
            COMPAREEQ b naWatchStatus "Effects not applied"
            JUMPT b label56
            ASSIGN naWatchStatus "Effects not applied"
            CALLSTATIC Debug Trace ::NoneVar "Natural Athletics RC7: Effects not applied" 0
            label56:
            JUMP label59
            label57:
            COMPAREEQ b naWatchStatus "Magnitude mismatch"
            JUMPT b label58
            ASSIGN naWatchStatus "Magnitude mismatch"
            CALLSTATIC Debug Trace ::NoneVar "Natural Athletics RC7: Magnitude mismatch" 0
            label58:
            JUMP label59
            label59:
            COMPARELT b naWatchFailures 3
            JUMPF b label60
            IADD naWatchFailures naWatchFailures 1
            label60:
            ASSIGN naWatchPhase 0
            ASSIGN forceRefresh False
            ASSIGN trainingApplied ::retryNow
            JUMP label61
            label61:
            CALLMETHOD RefreshBreath self ::NoneVar p breathTarget
            label62:
            RETURN None
          .endCode
        .endFunction
        .function ReadRate
          .userFlags 0
          .docString ""
          .return Float
          .paramTable
            .param fid Int
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local g GlobalVariable
            .local form Form
            .local b Bool
            .local r Float
          .endLocalTable
          .code
            COMPAREEQ b fid 2058
            JUMPF b label0
            ASSIGN g swimSetting
            JUMP label1
            label0:
            ASSIGN g breathSetting
            label1:
            COMPAREEQ b g None
            JUMPF b label3
            CALLSTATIC Game GetFormFromFile form fid "NaturalAthletics.esp"
            CAST g form
            COMPAREEQ b fid 2058
            JUMPF b label2
            ASSIGN swimSetting g
            JUMP label3
            label2:
            ASSIGN breathSetting g
            label3:
            COMPAREEQ b g None
            JUMPF b label4
            RETURN 0.2
            label4:
            CALLMETHOD GetValue g r
            COMPARELT b r 0.0
            JUMPF b label5
            RETURN 0.0
            label5:
            COMPAREGT b r 1.0
            JUMPF b label6
            RETURN 1.0
            label6:
            RETURN r
          .endCode
        .endFunction
        .function RefreshBreath
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param player Actor
            .param requested Float
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local b Bool
            .local curBase Float
            .local curMult Float
            .local origBase Float
            .local origMult Float
            .local lastBase Float
            .local lastMult Float
            .local newBase Float
            .local newMult Float
            .local scale Float
            .local scratch Float
            .local saved Bool
          .endLocalTable
          .code
            JUMPT forceRefresh label0
            COMPAREEQ b requested breathLastRequest
            JUMPT b label10
            label0:
            CALLMETHOD IsSwimming player b
            JUMPT b label8
            CALLSTATIC PO3_SKSEFunctions IsActorUnderwater b player
            JUMPT b label8
            CALLSTATIC Game GetGameSettingFloat curBase "fActorSwimBreathBase"
            CALLSTATIC Game GetGameSettingFloat curMult "fActorSwimBreathMult"
            CALLSTATIC JsonUtil GetFloatValue origBase "NaturalAthleticsBreath" "originalBase" -1.0
            CALLSTATIC JsonUtil GetFloatValue origMult "NaturalAthleticsBreath" "originalMult" -1.0
            CALLSTATIC JsonUtil GetFloatValue lastBase "NaturalAthleticsBreath" "lastBase" -1.0
            CALLSTATIC JsonUtil GetFloatValue lastMult "NaturalAthleticsBreath" "lastMult" -1.0
            COMPARELT b origBase 0.0
            JUMPT b label1
            COMPARELT b origMult 0.0
            JUMPT b label1
            JUMP label2
            label1:
            COMPARELTE b requested 0.0
            JUMPT b label9
            COMPARELT b curBase 0.0
            JUMPT b label6
            COMPARELT b curMult 0.0
            JUMPT b label6
            ASSIGN origBase curBase
            ASSIGN origMult curMult
            JUMP label4
            label2:
            CALLMETHOD Near self b curBase origBase
            JUMPF b label3
            CALLMETHOD Near self b curMult origMult
            JUMPT b label4
            label3:
            CALLMETHOD Near self b curBase lastBase
            JUMPF b label6
            CALLMETHOD Near self b curMult lastMult
            JUMPF b label6
            label4:
            FDIVIDE scale requested 100.0
            FADD scale scale 1.0
            FMULTIPLY newBase origBase scale
            FMULTIPLY newMult origMult scale
            CALLMETHOD Near self b curBase newBase
            JUMPF b label5
            CALLMETHOD Near self b curMult newMult
            JUMPT b label9
            label5:
            CALLSTATIC JsonUtil SetFloatValue scratch "NaturalAthleticsBreath" "originalBase" origBase
            CALLSTATIC JsonUtil SetFloatValue scratch "NaturalAthleticsBreath" "originalMult" origMult
            CALLSTATIC JsonUtil SetFloatValue scratch "NaturalAthleticsBreath" "lastBase" newBase
            CALLSTATIC JsonUtil SetFloatValue scratch "NaturalAthleticsBreath" "lastMult" newMult
            CALLSTATIC JsonUtil Save saved "NaturalAthleticsBreath" True
            JUMPF saved label7
            CALLSTATIC Game SetGameSettingFloat ::NoneVar "fActorSwimBreathBase" newBase
            CALLSTATIC Game SetGameSettingFloat ::NoneVar "fActorSwimBreathMult" newMult
            JUMP label9
            label6:
            CALLSTATIC Debug Notification ::NoneVar "Natural Athletics: breath settings changed by another mod; not overwritten."
            JUMP label9
            label7:
            CALLSTATIC Debug Notification ::NoneVar "Natural Athletics: breath settings not changed (could not save baseline)."
            JUMP label9
            label8:
            ASSIGN breathLastRequest -1.0
            JUMP label10
            label9:
            ASSIGN breathLastRequest requested
            label10:
            RETURN None
          .endCode
        .endFunction
        .function Near
          .userFlags 0
          .docString ""
          .return Bool
          .paramTable
            .param x Float
            .param y Float
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local delta Float
            .local b Bool
          .endLocalTable
          .code
            FSUBTRACT delta x y
            COMPARELT b delta -0.00001
            JUMPT b label0
            COMPAREGT b delta 0.00001
            JUMPT b label0
            RETURN True
            label0:
            RETURN False
          .endCode
        .endFunction
        .function ResolveTraining
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local form Form
            .local b Bool
          .endLocalTable
          .code
            COMPAREEQ b trainEnabled None
            JUMPF b label0
            CALLSTATIC Game GetFormFromFile form 2060 "NaturalAthletics.esp"
            CAST trainEnabled form
            label0:
            COMPAREEQ b trainDistance None
            JUMPF b label1
            CALLSTATIC Game GetFormFromFile form 2061 "NaturalAthletics.esp"
            CAST trainDistance form
            label1:
            COMPAREEQ b trainReward None
            JUMPF b label2
            CALLSTATIC Game GetFormFromFile form 2062 "NaturalAthletics.esp"
            CAST trainReward form
            label2:
            COMPAREEQ b trainNotify None
            JUMPF b label3
            CALLSTATIC Game GetFormFromFile form 2063 "NaturalAthletics.esp"
            CAST trainNotify form
            label3:
            COMPAREEQ b trainAbility None
            JUMPF b label4
            CALLSTATIC Game GetFormFromFile form 2065 "NaturalAthletics.esp"
            CAST trainAbility form
            label4:
            RETURN None
          .endCode
        .endFunction
        .function ResetTrainingSample
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            ASSIGN sampleValid False
            ASSIGN trainingApplied -1.0
            CALLMETHOD RegisterForMenu self ::NoneVar "Loading Menu"
            CALLMETHOD RegisterForMenu self ::NoneVar "MapMenu"
            CALLMETHOD RegisterForMenu self ::NoneVar "Journal Menu"
            CALLMETHOD RegisterForMenu self ::NoneVar "Sleep/Wait Menu"
            CALLMETHOD RegisterForMenu self ::NoneVar "Fader Menu"
            CALLMETHOD RegisterForMenu self ::NoneVar "Console"
            RETURN None
          .endCode
        .endFunction
        .function OnMenuOpen
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param menuName String
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            ASSIGN sampleValid False
            RETURN None
          .endCode
        .endFunction
        .function OnMenuClose
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param menuName String
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            ASSIGN sampleValid False
            CALLMETHOD NAWakeIfStale self ::NoneVar
            RETURN None
          .endCode
        .endFunction
        .function RefreshTraining
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param p Actor
            .param master Float
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local b Bool
            .local v Float
            .local meters Float
            .local reward Float
          .endLocalTable
          .code
            CALLMETHOD ResolveTraining self ::NoneVar
            COMPAREEQ b trainAbility None
            JUMPT b label2
            COMPARELTE b master 0.0
            JUMPT b label0
            COMPAREEQ b trainEnabled None
            JUMPT b label0
            COMPAREEQ b trainDistance None
            JUMPT b label0
            COMPAREEQ b trainReward None
            JUMPT b label0
            COMPAREEQ b trainNotify None
            JUMPT b label0
            CALLMETHOD GetValue trainEnabled v
            COMPARELTE b v 0.0
            JUMPT b label0
            CALLMETHOD GetValue trainDistance meters
            CALLMETHOD GetValue trainReward reward
            COMPARELT b meters 100.0
            JUMPT b label0
            COMPAREGT b meters 10000.0
            JUMPT b label0
            COMPARELT b reward 0.1
            JUMPT b label0
            COMPAREGT b reward 10.0
            JUMPT b label0
            CALLMETHOD TrackDistance self ::NoneVar p meters reward
            JUMP label1
            label0:
            ASSIGN sampleValid False
            label1:
            CALLMETHOD SyncTrainingAbility self ::NoneVar p master
            RETURN None
            label2:
            ASSIGN sampleValid False
            RETURN None
          .endCode
        .endFunction
        .function TrackDistance
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param p Actor
            .param meters Float
            .param reward Float
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local b Bool
            .local sit Int
            .local cell Cell
            .local world WorldSpace
            .local x Float
            .local y Float
            .local z Float
            .local now Float
            .local dt Float
            .local dx Float
            .local dy Float
            .local dz Float
            .local d2 Float
            .local tmp Float
            .local limit Float
            .local dist Float
            .local credit Float
            .local whole Int
            .local wholeF Float
            .local gain Float
            .local msg String
            .local part String
          .endLocalTable
          .code
            CALLSTATIC Utility IsInMenuMode b
            JUMPT b label4
            CALLSTATIC Game IsMovementControlsEnabled b
            JUMPF b label4
            CALLMETHOD IsDead p b
            JUMPT b label4
            CALLMETHOD IsOnMount p b
            JUMPT b label4
            CALLMETHOD IsFlying p b
            JUMPT b label4
            CALLMETHOD IsInKillMove p b
            JUMPT b label4
            CALLMETHOD IsUnconscious p b
            JUMPT b label4
            CALLMETHOD GetSitState p sit
            COMPAREEQ b sit 0
            JUMPF b label4
            CALLMETHOD IsSwimming p b
            JUMPT b label0
            CALLMETHOD GetAnimationVariableBool p b "bInJumpState"
            JUMPT b label4
            label0:
            CALLMETHOD GetParentCell p cell
            COMPAREEQ b cell None
            JUMPT b label4
            CALLMETHOD GetWorldSpace p world
            CALLMETHOD GetPositionX p x
            CALLMETHOD GetPositionY p y
            CALLMETHOD GetPositionZ p z
            CALLSTATIC Utility GetCurrentRealTime now
            JUMPF sampleValid label3
            COMPAREEQ b world sampleWorld
            JUMPF b label3
            COMPAREEQ b world None
            JUMPF b label1
            COMPAREEQ b cell sampleCell
            JUMPF b label3
            label1:
            FSUBTRACT dt now sampleTime
            COMPARELT b dt 0.0
            JUMPT b label3
            COMPARELT b dt 0.75
            JUMPT b label5
            COMPAREGT b dt 4.5
            JUMPT b label3
            FSUBTRACT dx x sampleX
            FSUBTRACT dy y sampleY
            FSUBTRACT dz z sampleZ
            ASSIGN sampleX x
            ASSIGN sampleY y
            ASSIGN sampleZ z
            ASSIGN sampleTime now
            ASSIGN sampleWorld world
            ASSIGN sampleCell cell
            COMPARELT b dz -350.0
            JUMPT b label4
            COMPAREGT b dz 350.0
            JUMPT b label4
            FMULTIPLY d2 dx dx
            FMULTIPLY tmp dy dy
            FADD d2 d2 tmp
            COMPARELT b d2 1.0
            JUMPT b label5
            FMULTIPLY limit dt 900.0
            FMULTIPLY limit limit limit
            COMPAREGT b d2 limit
            JUMPF b label2
            CALLMETHOD GetActorValue p tmp "SpeedMult"
            COMPARELTE b tmp 100.0
            JUMPT b label4
            FDIVIDE tmp tmp 100.0
            FMULTIPLY limit limit tmp
            FMULTIPLY limit limit tmp
            COMPAREGT b d2 limit
            JUMPT b label4
            label2:
            CALLSTATIC Math sqrt dist d2
            FDIVIDE dist dist 70.0
            JUMPF sampleValid label5
            FADD trainingTotal trainingTotal dist
            CALLMETHOD CreditTraining self gain dist meters reward
            RETURN None
            label3:
            ASSIGN sampleX x
            ASSIGN sampleY y
            ASSIGN sampleZ z
            ASSIGN sampleTime now
            ASSIGN sampleWorld world
            ASSIGN sampleCell cell
            ASSIGN sampleValid True
            RETURN None
            label4:
            ASSIGN sampleValid False
            label5:
            RETURN None
          .endCode
        .endFunction
        .function SyncTrainingAbility
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param p Actor
            .param master Float
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local target Float
            .local base Float
            .local desired Float
            .local delta Float
            .local diff Float
            .local b Bool
            .local has Bool
            .local msg String
            .local part String
            .local ::fmt63v Float
            .local ::fmt63sign Bool
            .local ::fmt63b Bool
            .local ::fmt63n Int
            .local ::fmt63whole Int
            .local ::fmt63rem Int
            .local ::fmt63part String
          .endLocalTable
          .code
            ASSIGN target 0.0
            COMPAREGT b master 0.0
            JUMPF b label0
            ASSIGN target earnedStamina
            label0:
            JUMPF trainingLegacyCleared label1
            JUMPT trainingPending label1
            COMPAREEQ b target trainingBaseApplied
            JUMPT b label12
            label1:
            CALLSTATIC Utility IsInMenuMode b
            JUMPT b label12
            CALLSTATIC Game IsMovementControlsEnabled b
            JUMPF b label12
            CALLMETHOD IsDead p b
            JUMPT b label12
            JUMPT trainingLegacyCleared label3
            CALLMETHOD HasSpell p has trainAbility
            JUMPF has label2
            CALLMETHOD RemoveSpell p b trainAbility
            JUMPF b label12
            CALLMETHOD HasSpell p has trainAbility
            JUMPT has label12
            label2:
            ASSIGN trainingLegacyCleared True
            label3:
            JUMPF trainingPending label5
            CALLMETHOD GetBaseActorValue p base "Stamina"
            FSUBTRACT diff base trainingPendingAfter
            COMPARELT b diff -0.005
            JUMPT b label4
            COMPAREGT b diff 0.005
            JUMPF b label6
            label4:
            FSUBTRACT diff base trainingPendingBefore
            COMPARELT b diff -0.005
            JUMPT b label12
            COMPAREGT b diff 0.005
            JUMPT b label12
            ASSIGN trainingPending False
            label5:
            FSUBTRACT delta target trainingBaseApplied
            COMPAREEQ b delta 0.0
            JUMPT b label12
            CALLMETHOD GetBaseActorValue p base "Stamina"
            FADD desired base delta
            COMPARELTE b desired 0.0
            JUMPT b label12
            ASSIGN trainingPendingBefore base
            ASSIGN trainingPendingAfter desired
            ASSIGN trainingPendingLedger target
            ASSIGN trainingPendingDelta delta
            ASSIGN trainingPending True
            CALLMETHOD SetActorValue p ::NoneVar "Stamina" desired
            CALLMETHOD GetBaseActorValue p base "Stamina"
            FSUBTRACT diff base trainingPendingAfter
            COMPARELT b diff -0.005
            JUMPT b label12
            COMPAREGT b diff 0.005
            JUMPT b label12
            label6:
            ASSIGN trainingBaseApplied trainingPendingLedger
            ASSIGN trainingPending False
            COMPARELTE b trainingPendingDelta 0.0
            JUMPT b label12
            COMPAREEQ b trainNotify None
            JUMPT b label12
            CALLMETHOD GetValue trainNotify base
            COMPARELTE b base 0.0
            JUMPT b label12
            ASSIGN ::fmt63v trainingPendingDelta
            COMPARELT ::fmt63sign ::fmt63v 0.0
            JUMPF ::fmt63sign label7
            FMULTIPLY ::fmt63v ::fmt63v -1.0
            label7:
            FMULTIPLY ::fmt63v ::fmt63v 100.0
            FADD ::fmt63v ::fmt63v 0.5
            CAST ::fmt63n ::fmt63v
            IDIVIDE ::fmt63whole ::fmt63n 100
            IMOD ::fmt63rem ::fmt63n 100
            CAST part ::fmt63whole
            COMPAREEQ ::fmt63b ::fmt63rem 0
            JUMPT ::fmt63b label10
            IMOD ::fmt63whole ::fmt63rem 10
            COMPAREEQ ::fmt63b ::fmt63whole 0
            JUMPF ::fmt63b label8
            IDIVIDE ::fmt63rem ::fmt63rem 10
            CAST ::fmt63part ::fmt63rem
            STRCAT part part "."
            STRCAT part part ::fmt63part
            JUMP label10
            label8:
            STRCAT part part "."
            COMPARELT ::fmt63b ::fmt63rem 10
            JUMPF ::fmt63b label9
            STRCAT part part "0"
            label9:
            CAST ::fmt63part ::fmt63rem
            STRCAT part part ::fmt63part
            label10:
            JUMPF ::fmt63sign label11
            COMPAREEQ ::fmt63b ::fmt63n 0
            JUMPT ::fmt63b label11
            STRCAT part "-" part
            label11:
            STRCAT msg "Natural Athletics: endurance improved. Base Stamina +" part
            CALLSTATIC Debug Notification ::NoneVar msg
            label12:
            RETURN None
          .endCode
        .endFunction
        .function GetTrainingSummary
          .userFlags 0
          .docString ""
          .return String
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local s String
            .local part String
            .local pct Int
            .local value Float
            .local m Int
            .local ::fmt4v Float
            .local ::fmt4sign Bool
            .local ::fmt4b Bool
            .local ::fmt4n Int
            .local ::fmt4whole Int
            .local ::fmt4rem Int
            .local ::fmt4part String
          .endLocalTable
          .code
            CAST m trainingTotal
            CAST part m
            STRCAT s "Distance credited: " part
            STRCAT s s " m\nStamina earned: "
            ASSIGN ::fmt4v earnedStamina
            COMPARELT ::fmt4sign ::fmt4v 0.0
            JUMPF ::fmt4sign label0
            FMULTIPLY ::fmt4v ::fmt4v -1.0
            label0:
            FMULTIPLY ::fmt4v ::fmt4v 100.0
            FADD ::fmt4v ::fmt4v 0.5
            CAST ::fmt4n ::fmt4v
            IDIVIDE ::fmt4whole ::fmt4n 100
            IMOD ::fmt4rem ::fmt4n 100
            CAST part ::fmt4whole
            COMPAREEQ ::fmt4b ::fmt4rem 0
            JUMPT ::fmt4b label3
            IMOD ::fmt4whole ::fmt4rem 10
            COMPAREEQ ::fmt4b ::fmt4whole 0
            JUMPF ::fmt4b label1
            IDIVIDE ::fmt4rem ::fmt4rem 10
            CAST ::fmt4part ::fmt4rem
            STRCAT part part "."
            STRCAT part part ::fmt4part
            JUMP label3
            label1:
            STRCAT part part "."
            COMPARELT ::fmt4b ::fmt4rem 10
            JUMPF ::fmt4b label2
            STRCAT part part "0"
            label2:
            CAST ::fmt4part ::fmt4rem
            STRCAT part part ::fmt4part
            label3:
            JUMPF ::fmt4sign label4
            COMPAREEQ ::fmt4b ::fmt4n 0
            JUMPT ::fmt4b label4
            STRCAT part "-" part
            label4:
            STRCAT s s part
            STRCAT s s "\nProgress to next reward: "
            FMULTIPLY value trainingCredit 100.0
            CAST pct value
            CAST part pct
            STRCAT s s part
            STRCAT s s "%"
            RETURN s
          .endCode
        .endFunction
        .function ReadIncrement
          .userFlags 0
          .docString ""
          .return Float
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local g GlobalVariable
            .local form Form
            .local v Float
            .local b Bool
          .endLocalTable
          .code
            ASSIGN g incrementSetting
            COMPAREEQ b g None
            JUMPF b label0
            CALLSTATIC Game GetFormFromFile form 2066 "NaturalAthletics.esp"
            CAST g form
            ASSIGN incrementSetting g
            label0:
            COMPAREEQ b g None
            JUMPF b label1
            RETURN 50.0
            label1:
            CALLMETHOD GetValue g v
            COMPARELT b v 0.0
            JUMPF b label2
            RETURN 0.0
            label2:
            COMPAREGT b v 1000.0
            JUMPF b label3
            RETURN 1000.0
            label3:
            RETURN v
          .endCode
        .endFunction
        .function MilestoneCount
          .userFlags 0
          .docString ""
          .return Int
          .paramTable
            .param reward Float
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local v Float
            .local n Int
            .local b Bool
          .endLocalTable
          .code
            JUMPF progressMigrated label0
            RETURN milestones
            label0:
            COMPARELTE b reward 0.0
            JUMPT b label1
            FDIVIDE v earnedStamina reward
            FADD v v 0.5
            CAST n v
            RETURN n
            label1:
            RETURN 0
          .endCode
        .endFunction
        .function CreditTraining
          .userFlags 0
          .docString ""
          .return Float
          .paramTable
            .param distance Float
            .param meters Float
            .param reward Float
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local count Int
            .local whole Int
            .local countF Float
            .local step Float
            .local cost Float
            .local remaining Float
            .local d Float
            .local gain Float
            .local b Bool
          .endLocalTable
          .code
            CALLMETHOD MilestoneCount self count reward
            ASSIGN milestones count
            ASSIGN progressMigrated True
            CALLMETHOD ReadIncrement self step
            CAST countF count
            FMULTIPLY cost countF step
            FADD cost cost meters
            FMULTIPLY remaining trainingCredit cost
            FADD d distance remaining
            ASSIGN whole 0
            label0:
            COMPARELT b d cost
            JUMPT b label1
            FSUBTRACT d d cost
            IADD whole whole 1
            IADD count count 1
            FADD cost cost step
            JUMP label0
            label1:
            FDIVIDE trainingCredit d cost
            ASSIGN milestones count
            CAST countF whole
            FMULTIPLY gain countF reward
            FADD earnedStamina earnedStamina gain
            RETURN gain
          .endCode
        .endFunction
        .function DashboardStat
          .userFlags 0
          .docString ""
          .return String
          .paramTable
            .param id Int
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local p Actor
            .local v Float
            .local base Float
            .local extra Float
            .local rate Float
            .local g GlobalVariable
            .local form Form
            .local count Int
            .local b Bool
            .local s String
            .local ::fmt164v Float
            .local ::fmt164sign Bool
            .local ::fmt164b Bool
            .local ::fmt164n Int
            .local ::fmt164whole Int
            .local ::fmt164rem Int
            .local ::fmt164part String
            .local ::fmt167v Float
            .local ::fmt167sign Bool
            .local ::fmt167b Bool
            .local ::fmt167n Int
            .local ::fmt167whole Int
            .local ::fmt167rem Int
            .local ::fmt167part String
            .local ::displayPart String
            .local ::displayb Bool
            .local ::displayversion Int
            .local ::displaybase MagicEffect
            .local ::displayarr ActiveMagicEffect[]
            .local ::displayfx ActiveMagicEffect
            .local ::displayn Int
            .local ::display0present Bool
            .local ::display0known Bool
            .local ::display0mag Float
            .local ::display1present Bool
            .local ::display1known Bool
            .local ::display1mag Float
            .local display0fmtv Float
            .local display0fmtsign Bool
            .local display0fmtb Bool
            .local display0fmtn Int
            .local display0fmtwhole Int
            .local display0fmtrem Int
            .local display0fmtpart String
            .local display1fmtv Float
            .local display1fmtsign Bool
            .local display1fmtb Bool
            .local display1fmtn Int
            .local display1fmtwhole Int
            .local display1fmtrem Int
            .local display1fmtpart String
          .endLocalTable
          .code
            CALLSTATIC Game GetPlayer p
            COMPAREEQ b p None
            JUMPT b label47
            CALLMETHOD GetValue ::StartingStamina_var base
            COMPARELT b base 0.0
            JUMPF b label0
            CALLMETHOD GetValue ::ResolvedBaseline_var base
            COMPARELT b base 0.0
            JUMPF b label0
            ASSIGN base 100.0
            label0:
            COMPAREEQ b id 0
            JUMPT b label1
            COMPAREEQ b id 1
            JUMPT b label2
            COMPAREEQ b id 2
            JUMPT b label3
            COMPAREEQ b id 3
            JUMPT b label7
            COMPAREEQ b id 4
            JUMPT b label8
            COMPAREEQ b id 5
            JUMPT b label10
            COMPAREEQ b id 6
            JUMPT b label13
            COMPAREEQ b id 7
            JUMPT b label11
            COMPAREEQ b id 8
            JUMPT b label14
            COMPAREEQ b id 9
            JUMPT b label15
            COMPAREEQ b id 10
            JUMPT b label12
            COMPAREEQ b id 11
            JUMPT b label16
            COMPAREEQ b id 12
            JUMPT b label17
            COMPAREEQ b id 13
            JUMPT b label18
            COMPAREEQ b id 14
            JUMPT b label48
            JUMP label47
            label1:
            ASSIGN v base
            JUMP label41
            label2:
            CALLMETHOD GetActorValueMax p v "Stamina"
            JUMP label41
            label3:
            CALLMETHOD GetValue ::Enabled_var v
            COMPARELTE b v 0.0
            JUMPT b label9
            CALLMETHOD GetActorValueMax p v "Stamina"
            FSUBTRACT extra v base
            COMPARELTE b extra 0.0
            JUMPT b label9
            CALLSTATIC Game GetFormFromFile form 2056 "NaturalAthletics.esp"
            CAST g form
            ASSIGN rate 0.2
            COMPAREEQ b g None
            JUMPT b label4
            CALLMETHOD GetValue g rate
            label4:
            COMPARELT b rate 0.0
            JUMPF b label5
            ASSIGN rate 0.0
            label5:
            COMPAREGT b rate 1.0
            JUMPF b label6
            ASSIGN rate 1.0
            label6:
            FMULTIPLY v extra rate
            JUMP label24
            label7:
            CALLMETHOD GetValue ::Enabled_var v
            COMPARELTE b v 0.0
            JUMPT b label9
            CALLMETHOD GetActorValueMax p v "Stamina"
            FSUBTRACT extra v base
            COMPARELTE b extra 0.0
            JUMPT b label9
            CALLMETHOD ReadRate self rate 2058
            FMULTIPLY v extra rate
            JUMP label24
            label8:
            CALLMETHOD GetValue ::Enabled_var v
            COMPARELTE b v 0.0
            JUMPT b label9
            CALLMETHOD GetActorValueMax p v "Stamina"
            FSUBTRACT extra v base
            COMPARELTE b extra 0.0
            JUMPT b label9
            CALLMETHOD ReadRate self rate 2059
            FMULTIPLY v extra rate
            JUMP label24
            label9:
            ASSIGN v 0.0
            JUMP label24
            label10:
            ASSIGN v earnedStamina
            JUMP label41
            label11:
            ASSIGN v trainingTotal
            JUMP label23
            label12:
            FMULTIPLY v trainingCredit 100.0
            JUMP label24
            label13:
            CALLSTATIC Game GetFormFromFile form 2062 "NaturalAthletics.esp"
            CAST g form
            COMPAREEQ b g None
            JUMPT b label47
            CALLMETHOD GetValue g rate
            COMPARELTE b rate 0.0
            JUMPT b label47
            CALLMETHOD MilestoneCount self count rate
            CAST s count
            RETURN s
            label14:
            CALLSTATIC Game GetFormFromFile form 2062 "NaturalAthletics.esp"
            CAST g form
            COMPAREEQ b g None
            JUMPT b label47
            CALLMETHOD GetValue g rate
            COMPARELTE b rate 0.0
            JUMPT b label47
            CALLMETHOD MilestoneCount self count rate
            CALLSTATIC Game GetFormFromFile form 2061 "NaturalAthletics.esp"
            CAST g form
            COMPAREEQ b g None
            JUMPT b label47
            CALLMETHOD GetValue g base
            COMPARELTE b base 0.0
            JUMPT b label47
            CALLMETHOD ReadIncrement self rate
            CAST v count
            FMULTIPLY v v rate
            FADD v v base
            JUMP label23
            label15:
            CALLSTATIC Game GetFormFromFile form 2062 "NaturalAthletics.esp"
            CAST g form
            COMPAREEQ b g None
            JUMPT b label47
            CALLMETHOD GetValue g rate
            COMPARELTE b rate 0.0
            JUMPT b label47
            CALLMETHOD MilestoneCount self count rate
            CALLSTATIC Game GetFormFromFile form 2061 "NaturalAthletics.esp"
            CAST g form
            COMPAREEQ b g None
            JUMPT b label47
            CALLMETHOD GetValue g base
            COMPARELTE b base 0.0
            JUMPT b label47
            CALLMETHOD ReadIncrement self rate
            CAST v count
            FMULTIPLY v v rate
            FADD v v base
            FSUBTRACT extra 1.0 trainingCredit
            FMULTIPLY v v extra
            JUMP label23
            label16:
            CALLMETHOD GetBaseActorValue p v "Stamina"
            JUMP label41
            label17:
            ASSIGN v trainingBaseApplied
            JUMP label41
            label18:
            JUMPF trainingPending label19
            RETURN "Pending verification"
            label19:
            JUMPT trainingLegacyCleared label20
            RETURN "Awaiting migration"
            label20:
            CALLMETHOD GetValue ::Enabled_var v
            COMPARELTE b v 0.0
            JUMPF b label21
            RETURN "Master disabled"
            label21:
            COMPAREEQ b trainingBaseApplied earnedStamina
            JUMPT b label22
            RETURN "Awaiting application"
            label22:
            RETURN "Applied"
            label23:
            CAST count v
            CAST s count
            STRCAT s s " m"
            RETURN s
            label24:
            ASSIGN ::fmt164v v
            COMPARELT ::fmt164sign ::fmt164v 0.0
            JUMPF ::fmt164sign label25
            FMULTIPLY ::fmt164v ::fmt164v -1.0
            label25:
            FMULTIPLY ::fmt164v ::fmt164v 100.0
            FADD ::fmt164v ::fmt164v 0.5
            CAST ::fmt164n ::fmt164v
            IDIVIDE ::fmt164whole ::fmt164n 100
            IMOD ::fmt164rem ::fmt164n 100
            CAST s ::fmt164whole
            COMPAREEQ ::fmt164b ::fmt164rem 0
            JUMPT ::fmt164b label28
            IMOD ::fmt164whole ::fmt164rem 10
            COMPAREEQ ::fmt164b ::fmt164whole 0
            JUMPF ::fmt164b label26
            IDIVIDE ::fmt164rem ::fmt164rem 10
            CAST ::fmt164part ::fmt164rem
            STRCAT s s "."
            STRCAT s s ::fmt164part
            JUMP label28
            label26:
            STRCAT s s "."
            COMPARELT ::fmt164b ::fmt164rem 10
            JUMPF ::fmt164b label27
            STRCAT s s "0"
            label27:
            CAST ::fmt164part ::fmt164rem
            STRCAT s s ::fmt164part
            label28:
            JUMPF ::fmt164sign label29
            COMPAREEQ ::fmt164b ::fmt164n 0
            JUMPT ::fmt164b label29
            STRCAT s "-" s
            label29:
            STRCAT s s "%"
            COMPAREEQ b id 2
            JUMPF b label40
            STRCAT s s " / "
            COMPAREEQ ::displayb ::AthleticsAbility_var None
            JUMPT ::displayb label38
            CALLMETHOD GetNumEffects ::AthleticsAbility_var ::displayn
            COMPAREEQ ::displayb ::displayn 2
            JUMPF ::displayb label38
            CALLSTATIC SKSE GetPluginVersion ::displayversion "powerofthree's Papyrus Extender"
            CALLMETHOD GetNthEffectMagicEffect ::AthleticsAbility_var ::displaybase 0
            COMPAREEQ ::displayb ::displaybase None
            JUMPT ::displayb label38
            CALLMETHOD NAEffectActive self ::displayb p ::displaybase ::displayversion
            JUMPF ::displayb label31
            COMPARELT ::displayb ::displayversion 0
            JUMPT ::displayb label30
            ASSIGN ::displayPart "active"
            JUMP label33
            label30:
            ASSIGN ::displayPart "present?"
            JUMP label33
            label31:
            CALLMETHOD HasMagicEffect p ::displayb ::displaybase
            JUMPF ::displayb label32
            ASSIGN ::displayPart "inactive"
            JUMP label33
            label32:
            ASSIGN ::displayPart "absent"
            label33:
            STRCAT s s ::displayPart
            STRCAT s s " / "
            CALLMETHOD GetNthEffectMagicEffect ::AthleticsAbility_var ::displaybase 1
            COMPAREEQ ::displayb ::displaybase None
            JUMPT ::displayb label38
            CALLMETHOD NAEffectActive self ::displayb p ::displaybase ::displayversion
            JUMPF ::displayb label35
            COMPARELT ::displayb ::displayversion 0
            JUMPT ::displayb label34
            ASSIGN ::displayPart "active"
            JUMP label37
            label34:
            ASSIGN ::displayPart "present?"
            JUMP label37
            label35:
            CALLMETHOD HasMagicEffect p ::displayb ::displaybase
            JUMPF ::displayb label36
            ASSIGN ::displayPart "inactive"
            JUMP label37
            label36:
            ASSIGN ::displayPart "absent"
            label37:
            STRCAT s s ::displayPart
            JUMP label39
            label38:
            STRCAT s s "? / ?"
            label39:
            COMPAREEQ ::displayb naWatchStatus "Active"
            JUMPT ::displayb label40
            STRCAT s s " ["
            STRCAT s s naWatchStatus
            STRCAT s s "]"
            label40:
            RETURN s
            label41:
            ASSIGN ::fmt167v v
            COMPARELT ::fmt167sign ::fmt167v 0.0
            JUMPF ::fmt167sign label42
            FMULTIPLY ::fmt167v ::fmt167v -1.0
            label42:
            FMULTIPLY ::fmt167v ::fmt167v 100.0
            FADD ::fmt167v ::fmt167v 0.5
            CAST ::fmt167n ::fmt167v
            IDIVIDE ::fmt167whole ::fmt167n 100
            IMOD ::fmt167rem ::fmt167n 100
            CAST s ::fmt167whole
            COMPAREEQ ::fmt167b ::fmt167rem 0
            JUMPT ::fmt167b label45
            IMOD ::fmt167whole ::fmt167rem 10
            COMPAREEQ ::fmt167b ::fmt167whole 0
            JUMPF ::fmt167b label43
            IDIVIDE ::fmt167rem ::fmt167rem 10
            CAST ::fmt167part ::fmt167rem
            STRCAT s s "."
            STRCAT s s ::fmt167part
            JUMP label45
            label43:
            STRCAT s s "."
            COMPARELT ::fmt167b ::fmt167rem 10
            JUMPF ::fmt167b label44
            STRCAT s s "0"
            label44:
            CAST ::fmt167part ::fmt167rem
            STRCAT s s ::fmt167part
            label45:
            JUMPF ::fmt167sign label46
            COMPAREEQ ::fmt167b ::fmt167n 0
            JUMPT ::fmt167b label46
            STRCAT s "-" s
            label46:
            RETURN s
            label47:
            RETURN "Unavailable"
            label48:
            CALLMETHOD GetValue ::Enabled_var v
            COMPARELTE b v 0.0
            JUMPT b label9
            CALLMETHOD GetActorValueMax p v "Stamina"
            FSUBTRACT extra v base
            COMPARELTE b extra 0.0
            JUMPT b label9
            CALLMETHOD NAJumpRate self rate
            FMULTIPLY v extra rate
            JUMP label24
          .endCode
        .endFunction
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
        .function NAEffectActive
          .userFlags 0
          .docString ""
          .return Bool
          .paramTable
            .param actor Actor
            .param effect MagicEffect
            .param ver Int
          .endParamTable
          .localTable
            .local b Bool
          .endLocalTable
          .code
            COMPARELT b ver 0
            JUMPT b label0
            CALLSTATIC PO3_SKSEFunctions HasActiveMagicEffect b actor effect
            RETURN b
            label0:
            CALLMETHOD HasMagicEffect actor b effect
            RETURN b
          .endCode
        .endFunction
        .function NAReadMagnitude
          .userFlags 0
          .docString ""
          .return Float
          .paramTable
            .param actor Actor
            .param effect MagicEffect
          .endParamTable
          .localTable
            .local b Bool
            .local arr ActiveMagicEffect[]
            .local n Int
            .local fx ActiveMagicEffect
            .local source Form
            .local mag Float
          .endLocalTable
          .code
            CALLSTATIC PO3_SKSEFunctions GetActiveMagicEffects arr actor effect
            COMPAREEQ b arr None
            JUMPT b label0
            ARRAYLENGTH n arr
            COMPAREEQ b n 1
            JUMPF b label0
            ARRAYGETELEMENT fx arr 0
            COMPAREEQ b fx None
            JUMPT b label0
            CALLSTATIC PO3_SKSEFunctions GetActiveEffectSpell source fx
            COMPAREEQ b source ::AthleticsAbility_var
            JUMPF b label0
            CALLMETHOD GetMagnitude fx mag
            COMPAREGT b mag 0.0
            JUMPF b label0
            RETURN mag
            label0:
            RETURN -1.0
          .endCode
        .endFunction
        .function NAClearOwnOrphans
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param actor Actor
            .param effect MagicEffect
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local b Bool
            .local arr ActiveMagicEffect[]
            .local n Int
            .local fx ActiveMagicEffect
            .local source Form
          .endLocalTable
          .code
            CALLSTATIC PO3_SKSEFunctions GetActiveMagicEffects arr actor effect
            COMPAREEQ b arr None
            JUMPT b label2
            ARRAYLENGTH n arr
            COMPAREGT b n 0
            JUMPF b label2
            label0:
            ISUBTRACT n n 1
            ARRAYGETELEMENT fx arr n
            COMPAREEQ b fx None
            JUMPT b label1
            CALLSTATIC PO3_SKSEFunctions GetActiveEffectSpell source fx
            COMPAREEQ b source ::AthleticsAbility_var
            JUMPF b label1
            CALLMETHOD Dispel fx ::NoneVar
            label1:
            COMPAREGT b n 0
            JUMPT b label0
            label2:
            RETURN None
          .endCode
        .endFunction
        .function NASetDefinition
          .userFlags 0
          .docString ""
          .return Bool
          .paramTable
            .param speed Float
            .param jump Float
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local b Bool
            .local mag Float
            .local diff Float
          .endLocalTable
          .code
            CALLMETHOD GetNthEffectMagnitude ::AthleticsAbility_var mag 0
            FSUBTRACT diff mag speed
            COMPARELT b diff -0.001
            JUMPT b label0
            COMPAREGT b diff 0.001
            JUMPF b label1
            label0:
            CALLMETHOD SetNthEffectMagnitude ::AthleticsAbility_var ::NoneVar 0 speed
            CALLMETHOD GetNthEffectMagnitude ::AthleticsAbility_var mag 0
            FSUBTRACT diff mag speed
            COMPARELT b diff -0.001
            JUMPT b label4
            COMPAREGT b diff 0.001
            JUMPT b label4
            label1:
            CALLMETHOD GetNthEffectMagnitude ::AthleticsAbility_var mag 1
            FSUBTRACT diff mag jump
            COMPARELT b diff -0.001
            JUMPT b label2
            COMPAREGT b diff 0.001
            JUMPF b label3
            label2:
            CALLMETHOD SetNthEffectMagnitude ::AthleticsAbility_var ::NoneVar 1 jump
            CALLMETHOD GetNthEffectMagnitude ::AthleticsAbility_var mag 1
            FSUBTRACT diff mag jump
            COMPARELT b diff -0.001
            JUMPT b label4
            COMPAREGT b diff 0.001
            JUMPT b label4
            label3:
            RETURN True
            label4:
            RETURN False
          .endCode
        .endFunction
        .function NAWakeIfStale
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local b Bool
            .local now Float
            .local elapsed Float
          .endLocalTable
          .code
            JUMPT naWatchBusy label1
            CALLSTATIC Utility GetCurrentRealTime now
            COMPARELT b naLastPulse 0.0
            JUMPT b label0
            FSUBTRACT elapsed now naLastPulse
            COMPARELT b elapsed 0.0
            JUMPT b label0
            COMPARELT b elapsed 45.0
            JUMPT b label1
            label0:
            ASSIGN naLastPulse now
            CALLMETHOD UnregisterForUpdate self ::NoneVar
            CALLMETHOD RegisterForSingleUpdate self ::NoneVar 1.0
            label1:
            RETURN None
          .endCode
        .endFunction
        .function OnUpdateGameTime
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            CALLMETHOD NAWakeIfStale self ::NoneVar
            CALLMETHOD UnregisterForUpdateGameTime self ::NoneVar
            CALLMETHOD RegisterForSingleUpdateGameTime self ::NoneVar 1.0
            RETURN None
          .endCode
        .endFunction
        .function NAJumpRate
          .userFlags 0
          .docString ""
          .return Float
          .paramTable
          .endParamTable
          .localTable
            .local b Bool
            .local form Form
            .local r Float
          .endLocalTable
          .code
            COMPAREEQ b jumpRateSetting None
            JUMPF b label0
            CALLSTATIC Game GetFormFromFile form 2067 "NaturalAthletics.esp"
            CAST jumpRateSetting form
            label0:
            COMPAREEQ b jumpRateSetting None
            JUMPF b label1
            RETURN 0.1
            label1:
            CALLMETHOD GetValue jumpRateSetting r
            COMPARELT b r 0.0
            JUMPF b label2
            RETURN 0.0
            label2:
            COMPAREGT b r 1.0
            JUMPF b label3
            RETURN 1.0
            label3:
            RETURN r
          .endCode
        .endFunction
      .endState
    .endStateTable
  .endObject
.endObjectTable
