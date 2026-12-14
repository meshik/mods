Scriptname EU_MasterworkManual extends ActiveMagicEffect

EU_ManualTraining Property Training Auto
Potion Property Manual Auto
Potion Property MasterBook Auto
GlobalVariable Property Points Auto
String Property Skill Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
    If akTarget == Game.GetPlayer()
        Training.Study(akTarget, Manual, MasterBook, Points, Skill)
    EndIf
EndEvent
