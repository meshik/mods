Scriptname EU_ManualTraining extends Quest

Form Property Gold Auto
Message Property ConfirmStudy Auto

Bool Studying = False

Function Study(Actor Player, Potion Manual, Potion MasterBook, GlobalVariable Points, String Skill)
    If Studying
        Player.AddItem(Manual, 1, True)
        Return
    EndIf

    Studying = True
    If !TryStudy(Player, MasterBook, Points, Skill)
        Player.AddItem(Manual, 1, True)
    EndIf
    Studying = False
EndFunction

Bool Function TryStudy(Actor Player, Potion MasterBook, GlobalVariable Points, String Skill)
    Int Rank = Player.GetBaseActorValue(Skill) as Int
    If Rank < 100 || Rank >= 200
        Debug.Notification("Masterwork Manuals train base skills from 100 through 200.")
        Return False
    EndIf

    ; Training uses the Master price at 100 Rhetoric before discounts.
    Int MasterPrice = (7 * MasterBook.GetGoldValue() + 2) / 4
    Int Fee = StudyFee(MasterPrice, Rank - 99)
    If !CanAfford(Player, Points, Fee)
        Return False
    EndIf

    If ConfirmStudy.Show(Rank + 1, Fee) != 0
        Return False
    EndIf
    If (Player.GetBaseActorValue(Skill) as Int) != Rank
        Debug.Notification("Your skill changed. Use the manual again for an updated fee.")
        Return False
    EndIf
    If !CanAfford(Player, Points, Fee)
        Return False
    EndIf

    Player.SetActorValue(Skill, Rank + 1)
    If (Player.GetBaseActorValue(Skill) as Int) != Rank + 1
        Debug.Notification("The manual could not raise this skill.")
        Return False
    EndIf
    Player.RemoveItem(Gold, Fee, True)
    Points.Mod(-1)
    Debug.Notification("Masterwork training complete. New skill rank: " + (Rank + 1))
    Return True
EndFunction

Int Function StudyFee(Int Whole, Int Ranks)
    ; Carry fractional pennies separately so all 100 ranks round consistently.
    Int Fraction = 0
    While Ranks > 0
        Int ScaledWhole = Whole * 105
        Int Remainder = (ScaledWhole % 100) * 1000000 + Fraction * 105
        Whole = ScaledWhole / 100 + Remainder / 100000000
        Fraction = (Remainder / 100) % 1000000
        Ranks -= 1
    EndWhile
    Return Whole + (Fraction + 500000) / 1000000
EndFunction

Bool Function CanAfford(Actor Player, GlobalVariable Points, Int Fee)
    If Points.GetValue() < 1.0
        Debug.Notification("You need one point in this skill's training pool.")
        Return False
    EndIf
    If Player.GetItemCount(Gold) < Fee
        Debug.Notification("You need " + Fee + " pennies to study this manual.")
        Return False
    EndIf
    Return True
EndFunction
