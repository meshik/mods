.info
  .source "NAR_PlayerAlias.psc"
  .modifyTime 0
  .compileTime 0
  .user "NaturalArcaneRecovery"
  .computer "OfflineBuilder"
.endInfo
.userFlagsRef
.endUserFlagsRef
.objectTable
  .object NAR_PlayerAlias ReferenceAlias
    .userFlags 0
    .docString ""
    .autoState 
    .variableTable
      .variable ::State String
        .userFlags 0
        .initialValue ""
      .endVariable
      .variable memory Perk
        .userFlags 0
        .initialValue None
      .endVariable
      .variable blessing Spell
        .userFlags 0
        .initialValue None
      .endVariable
      .variable suppressed Bool
        .userFlags 0
        .initialValue False
      .endVariable
      .variable lastDay Float
        .userFlags 0
        .initialValue -1.0
      .endVariable
      .variable busy Bool
        .userFlags 0
        .initialValue False
      .endVariable
      .variable attempted Bool
        .userFlags 0
        .initialValue False
      .endVariable
      .variable lastPoll Float
        .userFlags 0
        .initialValue -1.0
      .endVariable
      .variable announced Bool
        .userFlags 0
        .initialValue False
      .endVariable
      .variable verifiedMemory Bool
        .userFlags 0
        .initialValue False
      .endVariable
      .variable lastGain Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable eligibility String
        .userFlags 0
        .initialValue "Unknown"
      .endVariable
      .variable ::Enabled_var GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable ::Status_var GlobalVariable
        .userFlags 0
        .initialValue None
      .endVariable
      .variable reportDays Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
      .variable reportGain Float
        .userFlags 0
        .initialValue 0.0
      .endVariable
    .endVariableTable
    .propertyTable
      .property Enabled GlobalVariable auto
        .userFlags 0
        .docString ""
        .autoVar ::Enabled_var
      .endProperty
      .property Status GlobalVariable auto
        .userFlags 0
        .docString ""
        .autoVar ::Status_var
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
            ASSIGN attempted False
            ASSIGN busy False
            ASSIGN lastPoll -1.0
            ASSIGN announced False
            CALLMETHOD UnregisterForUpdateGameTime self ::NoneVar
            CALLMETHOD UnregisterForUpdate self ::NoneVar
            CALLMETHOD RegisterForUpdate self ::NoneVar 10.0
            CALLMETHOD RegisterForUpdateGameTime self ::NoneVar 1.0
            CALLMETHOD UnregisterForSleep self ::NoneVar
            CALLMETHOD RegisterForSleep self ::NoneVar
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
            ASSIGN attempted False
            ASSIGN busy False
            ASSIGN lastPoll -1.0
            ASSIGN announced False
            CALLMETHOD UnregisterForUpdateGameTime self ::NoneVar
            CALLMETHOD UnregisterForUpdate self ::NoneVar
            CALLMETHOD RegisterForUpdate self ::NoneVar 10.0
            CALLMETHOD RegisterForUpdateGameTime self ::NoneVar 1.0
            CALLMETHOD UnregisterForSleep self ::NoneVar
            CALLMETHOD RegisterForSleep self ::NoneVar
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
            CALLMETHOD Pulse self ::NoneVar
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
            CALLMETHOD Pulse self ::NoneVar
            RETURN None
          .endCode
        .endFunction
        .function RepairStartup
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            JUMPT busy label0
            CALLMETHOD UnregisterForUpdateGameTime self ::NoneVar
            CALLMETHOD UnregisterForUpdate self ::NoneVar
            CALLMETHOD RegisterForUpdate self ::NoneVar 10.0
            CALLMETHOD RegisterForUpdateGameTime self ::NoneVar 1.0
            CALLMETHOD UnregisterForSleep self ::NoneVar
            CALLMETHOD RegisterForSleep self ::NoneVar
            label0:
            RETURN None
          .endCode
        .endFunction
        .function Pulse
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local now Float
            .local elapsed Float
            .local b Bool
            .local f Form
            .local initial Bool
            .local msg String
          .endLocalTable
          .code
            JUMPT busy label7
            ASSIGN busy True
            CALLSTATIC Utility GetCurrentGameTime now
            COMPARELT initial lastPoll 0.0
            JUMPT initial label0
            FSUBTRACT elapsed now lastPoll
            COMPARELT b elapsed 0.0
            JUMPT b label0
            COMPARELT b elapsed 0.0415
            JUMPT b label6
            label0:
            ASSIGN lastPoll now
            COMPAREEQ b ::Enabled_var None
            JUMPF b label1
            CALLSTATIC Game GetFormFromFile f 2049 "NaturalArcaneRecovery.esp"
            CAST ::Enabled_var f
            label1:
            COMPAREEQ b ::Enabled_var None
            JUMPT b label5
            COMPAREEQ b ::Status_var None
            JUMPF b label2
            CALLSTATIC Game GetFormFromFile f 2050 "NaturalArcaneRecovery.esp"
            CAST ::Status_var f
            label2:
            COMPAREEQ b ::Status_var None
            JUMPT b label5
            JUMPF initial label3
            CALLSTATIC Debug Notification ::NoneVar "Natural Arcane Recovery v0.8: controller started."
            label3:
            CALLMETHOD Refresh self ::NoneVar
            CALLMETHOD ReportBatch self ::NoneVar
            COMPARELT b lastDay 0.0
            JUMPT b label4
            ASSIGN lastPoll lastDay
            label4:
            JUMPF initial label6
            CALLMETHOD DashboardStat self msg 0
            STRCAT msg "Natural Arcane Recovery: " msg
            CALLSTATIC Debug Notification ::NoneVar msg
            JUMP label6
            label5:
            JUMPF initial label6
            CALLSTATIC Debug Notification ::NoneVar "Natural Arcane Recovery: settings globals missing."
            label6:
            ASSIGN busy False
            label7:
            RETURN None
          .endCode
        .endFunction
        .function SetStatus
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param code Float
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local old Float
            .local same Bool
          .endLocalTable
          .code
            CALLMETHOD GetValue ::Status_var old
            COMPAREEQ same old code
            JUMPT same label0
            CALLMETHOD SetValue ::Status_var ::NoneVar code
            label0:
            RETURN None
          .endCode
        .endFunction
        .function ResolveForms
          .userFlags 0
          .docString ""
          .return Bool
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local f Form
            .local ok Bool
          .endLocalTable
          .code
            CALLSTATIC Game GetFormFromFile f 1318295 "Skyrim.esm"
            CAST blessing f
            COMPAREEQ ok blessing None
            JUMPT ok label0
            CALLSTATIC Game GetFormFromFile f 781775 "Skyrim.esm"
            CAST memory f
            COMPAREEQ ok memory None
            JUMPT ok label0
            RETURN True
            label0:
            RETURN False
          .endCode
        .endFunction
        .function ReadSetting
          .userFlags 0
          .docString ""
          .return Float
          .paramTable
            .param id Int
            .param fallback Float
            .param minimum Float
            .param maximum Float
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local f Form
            .local g GlobalVariable
            .local v Float
            .local b Bool
          .endLocalTable
          .code
            CALLSTATIC Game GetFormFromFile f id "NaturalArcaneRecovery.esp"
            CAST g f
            COMPAREEQ b g None
            JUMPT b label2
            CALLMETHOD GetValue g v
            COMPARELT b v minimum
            JUMPF b label0
            ASSIGN v minimum
            label0:
            COMPAREGT b v maximum
            JUMPF b label1
            ASSIGN v maximum
            label1:
            RETURN v
            label2:
            RETURN fallback
          .endCode
        .endFunction
        .function DailyRate
          .userFlags 0
          .docString ""
          .return Float
          .paramTable
            .param p Actor
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local daily Float
            .local temp Float
            .local base Float
            .local rate Float
            .local val Float
            .local extra Float
            .local total Float
            .local b Bool
          .endLocalTable
          .code
            CALLMETHOD ReadSetting self daily 2051 15.0 0.0 50.0
            COMPARELTE b daily 0.0
            JUMPT b label9
            COMPAREEQ b p None
            JUMPT b label9
            CALLMETHOD ReadSetting self temp 2056 0.0 0.0 1.0
            ASSIGN total 0.0
            CALLMETHOD ReadSetting self rate 2053 0.1 0.0 1.0
            COMPARELTE b rate 0.0
            JUMPT b label2
            CALLMETHOD ReadSetting self base 2052 100.0 0.0 1000.0
            COMPARELTE b temp 0.0
            JUMPT b label0
            CALLMETHOD GetActorValueMax p val "Magicka"
            JUMP label1
            label0:
            CALLMETHOD GetBaseActorValue p val "Magicka"
            label1:
            FSUBTRACT extra val base
            COMPARELTE b extra 0.0
            JUMPT b label2
            FMULTIPLY extra extra rate
            FADD total total extra
            label2:
            CALLMETHOD ReadSetting self rate 2054 0.2 0.0 1.0
            COMPARELTE b rate 0.0
            JUMPT b label5
            CALLMETHOD ReadSetting self base 2058 15.0 0.0 100.0
            COMPARELTE b temp 0.0
            JUMPT b label3
            CALLMETHOD GetActorValue p val "Alteration"
            JUMP label4
            label3:
            CALLMETHOD GetBaseActorValue p val "Alteration"
            label4:
            FSUBTRACT extra val base
            COMPARELTE b extra 0.0
            JUMPT b label5
            FMULTIPLY extra extra rate
            FADD total total extra
            label5:
            CALLMETHOD ReadSetting self rate 2055 0.2 0.0 1.0
            COMPARELTE b rate 0.0
            JUMPT b label8
            CALLMETHOD ReadSetting self base 2059 15.0 0.0 100.0
            COMPARELTE b temp 0.0
            JUMPT b label6
            CALLMETHOD GetActorValue p val "Restoration"
            JUMP label7
            label6:
            CALLMETHOD GetBaseActorValue p val "Restoration"
            label7:
            FSUBTRACT extra val base
            COMPARELTE b extra 0.0
            JUMPT b label8
            FMULTIPLY extra extra rate
            FADD total total extra
            label8:
            FDIVIDE total total 100.0
            FADD total total 1.0
            FMULTIPLY daily daily total
            label9:
            RETURN daily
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
            .local now Float
            .local value Float
            .local elapsed Float
            .local amount Float
            .local fever Float
            .local after Float
            .local prior Float
            .local b Bool
            .local known Bool
            .local owns Bool
            .local required Bool
            .local msg String
            .local ::fmt87v Float
            .local ::fmt87sign Bool
            .local ::fmt87b Bool
            .local ::fmt87n Int
            .local ::fmt87whole Int
            .local ::fmt87rem Int
            .local ::fmt87part String
          .endLocalTable
          .code
            CALLSTATIC Game GetPlayer p
            COMPAREEQ b p None
            JUMPT b label20
            CALLSTATIC Utility GetCurrentGameTime now
            CALLMETHOD IsDead p b
            JUMPT b label19
            JUMPF attempted label0
            COMPAREEQ b blessing None
            JUMPT b label0
            COMPAREEQ b memory None
            JUMPF b label1
            label0:
            ASSIGN attempted True
            CALLMETHOD ResolveForms self b
            label1:
            COMPAREEQ b blessing None
            JUMPT b label13
            COMPAREEQ b memory None
            JUMPT b label13
            CALLMETHOD GetValue ::Status_var prior
            CALLMETHOD HasSpell p known blessing
            CALLMETHOD ReadSetting self value 2057 1.0 0.0 1.0
            COMPAREGT required value 0.0
            ASSIGN owns False
            COMPAREEQ b memory None
            JUMPT b label4
            CALLMETHOD HasPerk p owns memory
            JUMPF owns label2
            ASSIGN verifiedMemory True
            JUMP label4
            label2:
            JUMPT verifiedMemory label3
            JUMPF required label4
            label3:
            ASSIGN suppressed False
            ASSIGN verifiedMemory False
            label4:
            CALLMETHOD GetValue ::Enabled_var value
            COMPARELTE b value 0.0
            JUMPT b label15
            JUMPT owns label6
            JUMPF required label7
            ASSIGN eligibility "Not unlocked"
            COMPAREEQ b memory None
            JUMPT b label5
            CALLMETHOD SetStatus self ::NoneVar 2.0
            JUMP label19
            label5:
            CALLMETHOD SetStatus self ::NoneVar -5.0
            JUMP label19
            label6:
            ASSIGN eligibility "Memory verified"
            JUMP label8
            ASSIGN eligibility "Power ownership verified"
            JUMP label8
            label7:
            ASSIGN eligibility "Memory requirement off"
            label8:
            JUMPF known label9
            CALLMETHOD RemoveSpell p b blessing
            CALLMETHOD HasSpell p known blessing
            JUMPT known label14
            ASSIGN suppressed True
            CALLMETHOD SetStatus self ::NoneVar 1.0
            CALLSTATIC Debug Notification ::NoneVar "Blessing of the Discipline is now passive."
            JUMP label19
            label9:
            CALLMETHOD SetStatus self ::NoneVar 1.0
            COMPAREEQ b prior 1.0
            JUMPT b label10
            COMPAREEQ b prior -4.0
            JUMPF b label19
            label10:
            COMPARELT b lastDay 0.0
            JUMPT b label19
            FSUBTRACT elapsed now lastDay
            COMPARELT b elapsed 0.0
            JUMPT b label19
            COMPARELT b elapsed 0.0415
            JUMPT b label20
            FADD reportDays reportDays elapsed
            ASSIGN lastDay now
            CALLMETHOD GetActorValue p fever "LastFlattered"
            COMPAREGTE b fever 0.0
            JUMPT b label20
            COMPARELTE b fever -100.0
            JUMPT b label20
            CALLMETHOD DailyRate self amount p
            FMULTIPLY amount elapsed amount
            FNEGATE value fever
            COMPAREGT b amount value
            JUMPF b label11
            ASSIGN amount value
            label11:
            COMPAREGT b amount 0.0
            JUMPF b label20
            CALLMETHOD ModActorValue p ::NoneVar "LastFlattered" amount
            CALLMETHOD GetActorValue p after "LastFlattered"
            FSUBTRACT value after fever
            COMPARELTE b value 0.0
            JUMPT b label12
            ASSIGN lastGain value
            FADD reportGain reportGain value
            RETURN None
            label12:
            ASSIGN lastGain 0.0
            CALLMETHOD SetStatus self ::NoneVar -4.0
            COMPAREEQ b prior -4.0
            JUMPT b label20
            CALLSTATIC Debug Notification ::NoneVar "Natural Arcane Recovery: fever write not confirmed."
            RETURN None
            label13:
            ASSIGN eligibility "Power or memory not identified"
            CALLMETHOD SetStatus self ::NoneVar -1.0
            JUMP label19
            label14:
            CALLMETHOD SetStatus self ::NoneVar -2.0
            JUMP label19
            label15:
            ASSIGN eligibility "Disabled"
            JUMPF suppressed label17
            JUMPT known label16
            CALLMETHOD AddSpell p b blessing False
            CALLMETHOD HasSpell p known blessing
            JUMPF known label18
            label16:
            ASSIGN suppressed False
            label17:
            CALLMETHOD SetStatus self ::NoneVar 3.0
            JUMP label19
            label18:
            CALLMETHOD SetStatus self ::NoneVar -3.0
            label19:
            ASSIGN lastDay now
            label20:
            RETURN None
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
            .local temp Float
            .local rate Float
            .local base Float
            .local part Float
            .local total Float
            .local b Bool
            .local st String
            .local ::fmt188v Float
            .local ::fmt188sign Bool
            .local ::fmt188b Bool
            .local ::fmt188n Int
            .local ::fmt188whole Int
            .local ::fmt188rem Int
            .local ::fmt188part String
            .local ::fmt190v Float
            .local ::fmt190sign Bool
            .local ::fmt190b Bool
            .local ::fmt190n Int
            .local ::fmt190whole Int
            .local ::fmt190rem Int
            .local ::fmt190part String
            .local ::fmt193v Float
            .local ::fmt193sign Bool
            .local ::fmt193b Bool
            .local ::fmt193n Int
            .local ::fmt193whole Int
            .local ::fmt193rem Int
            .local ::fmt193part String
          .endLocalTable
          .code
            CALLSTATIC Game GetPlayer p
            COMPAREEQ b p None
            JUMPT b label66
            COMPAREEQ b id 0
            JUMPT b label0
            COMPAREEQ b id 1
            JUMPT b label11
            COMPAREEQ b id 2
            JUMPT b label13
            COMPAREEQ b id 3
            JUMPT b label20
            COMPAREEQ b id 4
            JUMPT b label27
            COMPAREEQ b id 5
            JUMPT b label16
            COMPAREEQ b id 6
            JUMPT b label23
            COMPAREEQ b id 7
            JUMPT b label30
            COMPAREEQ b id 8
            JUMPT b label34
            COMPAREEQ b id 9
            JUMPT b label44
            COMPAREEQ b id 10
            JUMPT b label45
            COMPAREEQ b id 11
            JUMPT b label46
            COMPAREEQ b id 12
            JUMPT b label47
            COMPAREEQ b id 13
            JUMPT b label48
            JUMP label66
            label0:
            COMPAREEQ b ::Enabled_var None
            JUMPT b label9
            COMPAREEQ b ::Status_var None
            JUMPT b label9
            CALLMETHOD GetValue ::Enabled_var v
            COMPARELTE b v 0.0
            JUMPT b label10
            CALLMETHOD GetValue ::Status_var v
            COMPAREEQ b v 1.0
            JUMPF b label1
            RETURN "Active"
            label1:
            COMPAREEQ b v 2.0
            JUMPF b label2
            RETURN "Memory required"
            label2:
            COMPAREEQ b v 3.0
            JUMPF b label3
            RETURN "Disabled"
            label3:
            COMPAREEQ b v 4.0
            JUMPF b label4
            RETURN "Power missing"
            label4:
            COMPAREEQ b v -1.0
            JUMPF b label5
            RETURN "Form lookup failed"
            label5:
            COMPAREEQ b v -2.0
            JUMPF b label6
            RETURN "Power removal failed"
            label6:
            COMPAREEQ b v -3.0
            JUMPF b label7
            RETURN "Power restore failed"
            label7:
            COMPAREEQ b v -4.0
            JUMPF b label8
            RETURN "Fever write unconfirmed"
            label8:
            COMPAREEQ b v -5.0
            JUMPF b label9
            RETURN "Memory or power ownership not verified"
            label9:
            RETURN "Initializing"
            label10:
            RETURN "Disabled"
            label11:
            CALLMETHOD GetActorValue p v "LastFlattered"
            FMULTIPLY v v -1.0
            COMPARELT b v 0.0
            JUMPF b label12
            ASSIGN v 0.0
            label12:
            JUMP label54
            label13:
            CALLMETHOD ReadSetting self temp 2056 0.0 0.0 1.0
            COMPARELTE b temp 0.0
            JUMPT b label14
            CALLMETHOD GetActorValueMax p v "Magicka"
            JUMP label15
            label14:
            CALLMETHOD GetBaseActorValue p v "Magicka"
            label15:
            JUMP label60
            label16:
            CALLMETHOD ReadSetting self temp 2056 0.0 0.0 1.0
            COMPARELTE b temp 0.0
            JUMPT b label17
            CALLMETHOD GetActorValueMax p v "Magicka"
            JUMP label18
            label17:
            CALLMETHOD GetBaseActorValue p v "Magicka"
            label18:
            CALLMETHOD ReadSetting self base 2052 100.0 0.0 1000.0
            CALLMETHOD ReadSetting self rate 2053 0.1 0.0 1.0
            FSUBTRACT v v base
            COMPARELT b v 0.0
            JUMPF b label19
            ASSIGN v 0.0
            label19:
            FMULTIPLY v v rate
            JUMP label54
            label20:
            CALLMETHOD ReadSetting self temp 2056 0.0 0.0 1.0
            COMPARELTE b temp 0.0
            JUMPT b label21
            CALLMETHOD GetActorValue p v "Alteration"
            JUMP label22
            label21:
            CALLMETHOD GetBaseActorValue p v "Alteration"
            label22:
            JUMP label60
            label23:
            CALLMETHOD ReadSetting self temp 2056 0.0 0.0 1.0
            COMPARELTE b temp 0.0
            JUMPT b label24
            CALLMETHOD GetActorValue p v "Alteration"
            JUMP label25
            label24:
            CALLMETHOD GetBaseActorValue p v "Alteration"
            label25:
            CALLMETHOD ReadSetting self base 2058 15.0 0.0 100.0
            CALLMETHOD ReadSetting self rate 2054 0.2 0.0 1.0
            FSUBTRACT v v base
            COMPARELT b v 0.0
            JUMPF b label26
            ASSIGN v 0.0
            label26:
            FMULTIPLY v v rate
            JUMP label54
            label27:
            CALLMETHOD ReadSetting self temp 2056 0.0 0.0 1.0
            COMPARELTE b temp 0.0
            JUMPT b label28
            CALLMETHOD GetActorValue p v "Restoration"
            JUMP label29
            label28:
            CALLMETHOD GetBaseActorValue p v "Restoration"
            label29:
            JUMP label60
            label30:
            CALLMETHOD ReadSetting self temp 2056 0.0 0.0 1.0
            COMPARELTE b temp 0.0
            JUMPT b label31
            CALLMETHOD GetActorValue p v "Restoration"
            JUMP label32
            label31:
            CALLMETHOD GetBaseActorValue p v "Restoration"
            label32:
            CALLMETHOD ReadSetting self base 2059 15.0 0.0 100.0
            CALLMETHOD ReadSetting self rate 2055 0.2 0.0 1.0
            FSUBTRACT v v base
            COMPARELT b v 0.0
            JUMPF b label33
            ASSIGN v 0.0
            label33:
            FMULTIPLY v v rate
            JUMP label54
            label34:
            ASSIGN total 0.0
            CALLMETHOD ReadSetting self temp 2056 0.0 0.0 1.0
            CALLMETHOD ReadSetting self base 2052 100.0 0.0 1000.0
            CALLMETHOD ReadSetting self rate 2053 0.1 0.0 1.0
            COMPARELTE b temp 0.0
            JUMPT b label35
            CALLMETHOD GetActorValueMax p v "Magicka"
            JUMP label36
            label35:
            CALLMETHOD GetBaseActorValue p v "Magicka"
            label36:
            FSUBTRACT v v base
            COMPARELTE b v 0.0
            JUMPT b label37
            FMULTIPLY part v rate
            FADD total total part
            label37:
            CALLMETHOD ReadSetting self base 2058 15.0 0.0 100.0
            CALLMETHOD ReadSetting self rate 2054 0.2 0.0 1.0
            COMPARELTE b temp 0.0
            JUMPT b label38
            CALLMETHOD GetActorValue p v "Alteration"
            JUMP label39
            label38:
            CALLMETHOD GetBaseActorValue p v "Alteration"
            label39:
            FSUBTRACT v v base
            COMPARELTE b v 0.0
            JUMPT b label40
            FMULTIPLY part v rate
            FADD total total part
            label40:
            CALLMETHOD ReadSetting self base 2059 15.0 0.0 100.0
            CALLMETHOD ReadSetting self rate 2055 0.2 0.0 1.0
            COMPARELTE b temp 0.0
            JUMPT b label41
            CALLMETHOD GetActorValue p v "Restoration"
            JUMP label42
            label41:
            CALLMETHOD GetBaseActorValue p v "Restoration"
            label42:
            FSUBTRACT v v base
            COMPARELTE b v 0.0
            JUMPT b label43
            FMULTIPLY part v rate
            FADD total total part
            label43:
            ASSIGN v total
            JUMP label54
            label44:
            CALLMETHOD DailyRate self v p
            FDIVIDE v v 1.0
            JUMP label60
            label45:
            CALLMETHOD DailyRate self v p
            FDIVIDE v v 24.0
            JUMP label60
            label46:
            CALLMETHOD DailyRate self v p
            FDIVIDE v v 3.0
            JUMP label60
            label47:
            RETURN eligibility
            label48:
            ASSIGN ::fmt188v lastGain
            COMPARELT ::fmt188sign ::fmt188v 0.0
            JUMPF ::fmt188sign label49
            FMULTIPLY ::fmt188v ::fmt188v -1.0
            label49:
            FMULTIPLY ::fmt188v ::fmt188v 100.0
            FADD ::fmt188v ::fmt188v 0.5
            CAST ::fmt188n ::fmt188v
            IDIVIDE ::fmt188whole ::fmt188n 100
            IMOD ::fmt188rem ::fmt188n 100
            CAST st ::fmt188whole
            COMPAREEQ ::fmt188b ::fmt188rem 0
            JUMPT ::fmt188b label52
            IMOD ::fmt188whole ::fmt188rem 10
            COMPAREEQ ::fmt188b ::fmt188whole 0
            JUMPF ::fmt188b label50
            IDIVIDE ::fmt188rem ::fmt188rem 10
            CAST ::fmt188part ::fmt188rem
            STRCAT st st "."
            STRCAT st st ::fmt188part
            JUMP label52
            label50:
            STRCAT st st "."
            COMPARELT ::fmt188b ::fmt188rem 10
            JUMPF ::fmt188b label51
            STRCAT st st "0"
            label51:
            CAST ::fmt188part ::fmt188rem
            STRCAT st st ::fmt188part
            label52:
            JUMPF ::fmt188sign label53
            COMPAREEQ ::fmt188b ::fmt188n 0
            JUMPT ::fmt188b label53
            STRCAT st "-" st
            label53:
            RETURN st
            label54:
            ASSIGN ::fmt190v v
            COMPARELT ::fmt190sign ::fmt190v 0.0
            JUMPF ::fmt190sign label55
            FMULTIPLY ::fmt190v ::fmt190v -1.0
            label55:
            FMULTIPLY ::fmt190v ::fmt190v 100.0
            FADD ::fmt190v ::fmt190v 0.5
            CAST ::fmt190n ::fmt190v
            IDIVIDE ::fmt190whole ::fmt190n 100
            IMOD ::fmt190rem ::fmt190n 100
            CAST st ::fmt190whole
            COMPAREEQ ::fmt190b ::fmt190rem 0
            JUMPT ::fmt190b label58
            IMOD ::fmt190whole ::fmt190rem 10
            COMPAREEQ ::fmt190b ::fmt190whole 0
            JUMPF ::fmt190b label56
            IDIVIDE ::fmt190rem ::fmt190rem 10
            CAST ::fmt190part ::fmt190rem
            STRCAT st st "."
            STRCAT st st ::fmt190part
            JUMP label58
            label56:
            STRCAT st st "."
            COMPARELT ::fmt190b ::fmt190rem 10
            JUMPF ::fmt190b label57
            STRCAT st st "0"
            label57:
            CAST ::fmt190part ::fmt190rem
            STRCAT st st ::fmt190part
            label58:
            JUMPF ::fmt190sign label59
            COMPAREEQ ::fmt190b ::fmt190n 0
            JUMPT ::fmt190b label59
            STRCAT st "-" st
            label59:
            STRCAT st st "%"
            RETURN st
            label60:
            ASSIGN ::fmt193v v
            COMPARELT ::fmt193sign ::fmt193v 0.0
            JUMPF ::fmt193sign label61
            FMULTIPLY ::fmt193v ::fmt193v -1.0
            label61:
            FMULTIPLY ::fmt193v ::fmt193v 100.0
            FADD ::fmt193v ::fmt193v 0.5
            CAST ::fmt193n ::fmt193v
            IDIVIDE ::fmt193whole ::fmt193n 100
            IMOD ::fmt193rem ::fmt193n 100
            CAST st ::fmt193whole
            COMPAREEQ ::fmt193b ::fmt193rem 0
            JUMPT ::fmt193b label64
            IMOD ::fmt193whole ::fmt193rem 10
            COMPAREEQ ::fmt193b ::fmt193whole 0
            JUMPF ::fmt193b label62
            IDIVIDE ::fmt193rem ::fmt193rem 10
            CAST ::fmt193part ::fmt193rem
            STRCAT st st "."
            STRCAT st st ::fmt193part
            JUMP label64
            label62:
            STRCAT st st "."
            COMPARELT ::fmt193b ::fmt193rem 10
            JUMPF ::fmt193b label63
            STRCAT st st "0"
            label63:
            CAST ::fmt193part ::fmt193rem
            STRCAT st st ::fmt193part
            label64:
            JUMPF ::fmt193sign label65
            COMPAREEQ ::fmt193b ::fmt193n 0
            JUMPT ::fmt193b label65
            STRCAT st "-" st
            label65:
            RETURN st
            label66:
            RETURN "Unavailable"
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
        .function OnSleepStop
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param abInterrupted Bool
          .endParamTable
          .localTable
            .local ::NoneVar None
          .endLocalTable
          .code
            CALLMETHOD Pulse self ::NoneVar
            RETURN None
          .endCode
        .endFunction
        .function ReportBatch
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
          .localTable
            .local ::NoneVar None
            .local value Float
            .local b Bool
            .local msg String
            .local ::fmt87v Float
            .local ::fmt87sign Bool
            .local ::fmt87b Bool
            .local ::fmt87n Int
            .local ::fmt87whole Int
            .local ::fmt87rem Int
            .local ::fmt87part String
          .endLocalTable
          .code
            COMPARELT b reportDays 0.249
            JUMPT b label5
            ASSIGN value reportGain
            ASSIGN reportDays 0.0
            ASSIGN reportGain 0.0
            COMPARELTE b value 0.0
            JUMPT b label5
            ASSIGN ::fmt87v value
            COMPARELT ::fmt87sign ::fmt87v 0.0
            JUMPF ::fmt87sign label0
            FMULTIPLY ::fmt87v ::fmt87v -1.0
            label0:
            FMULTIPLY ::fmt87v ::fmt87v 100.0
            FADD ::fmt87v ::fmt87v 0.5
            CAST ::fmt87n ::fmt87v
            IDIVIDE ::fmt87whole ::fmt87n 100
            IMOD ::fmt87rem ::fmt87n 100
            CAST msg ::fmt87whole
            COMPAREEQ ::fmt87b ::fmt87rem 0
            JUMPT ::fmt87b label3
            IMOD ::fmt87whole ::fmt87rem 10
            COMPAREEQ ::fmt87b ::fmt87whole 0
            JUMPF ::fmt87b label1
            IDIVIDE ::fmt87rem ::fmt87rem 10
            CAST ::fmt87part ::fmt87rem
            STRCAT msg msg "."
            STRCAT msg msg ::fmt87part
            JUMP label3
            label1:
            STRCAT msg msg "."
            COMPARELT ::fmt87b ::fmt87rem 10
            JUMPF ::fmt87b label2
            STRCAT msg msg "0"
            label2:
            CAST ::fmt87part ::fmt87rem
            STRCAT msg msg ::fmt87part
            label3:
            JUMPF ::fmt87sign label4
            COMPAREEQ ::fmt87b ::fmt87n 0
            JUMPT ::fmt87b label4
            STRCAT msg "-" msg
            label4:
            STRCAT msg "Natural Arcane Recovery: fever reduced by " msg
            STRCAT msg msg " points (combined)."
            CALLSTATIC Debug Notification ::NoneVar msg
            label5:
            RETURN None
          .endCode
        .endFunction
      .endState
    .endStateTable
  .endObject
.endObjectTable
