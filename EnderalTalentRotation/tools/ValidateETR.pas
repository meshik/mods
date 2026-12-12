unit ValidateETR;

var
  checked, errors: Integer;

procedure CheckTree(e: IInterface);
var
  i: Integer;
  message: string;
begin
  message := Check(e);
  if message <> '' then begin
    Inc(errors);
    AddMessage('ETR ERROR ' + Name(e) + ' | ' + message);
  end;
  for i := 0 to ElementCount(e) - 1 do
    CheckTree(ElementByIndex(e, i));
end;

function Process(e: IInterface): Integer;
begin
  Result := 0;
  if GetFileName(GetFile(e)) <> 'Enderal Talent Rotation.esp' then Exit;
  if (Signature(e) = 'TES4') or (Signature(e) = 'QUST') or (Signature(e) = 'FLST') then begin
    Inc(checked);
    CheckTree(e);
    AddMessage('ETR RECORD ' + Name(e));
    if Signature(e) = 'QUST' then
      AddMessage('ETR SEQ ID ' + IntToHex(FixedFormID(e), 8));
  end;
end;

function Finalize: Integer;
begin
  AddMessage('ETR RECORDS ' + IntToStr(checked) + ' ERRORS ' + IntToStr(errors));
  Result := 0;
end;

end.
