; -------------------------------------------------------------------------
; SCRIPT DEFINITIVO - BROKEN LANGUAGE v17.0 (VERSION LIMPIA Y ESTABLE)
; -------------------------------------------------------------------------

#define MyAppName "Broken Language"
#define MyAppVersion "17.0"
#define MyAppPublisher "Emicicx"
#define MyAppExeName "BROKEN_INTERPRETER.exe"
#define MyIDLEExeName "BROKEN_IDLE.exe"
#define MyAppAssocName MyAppName + " File"
#define MyAppAssocExt ".broken"
#define MyAppAssocKey "BrokenLanguageFile"

[Setup]
AppId={{CB426C33-E997-417E-9ECE-CC72EAC5ABA0}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={commonpf64}\{#MyAppName}
UninstallDisplayIcon={app}\{#MyIDLEExeName}
ChangesAssociations=yes
DisableProgramGroupPage=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile="C:\Users\EVOLVE\Desktop\cosas de emi\BROKEN\LICESIA.txt"
OutputDir=C:\Users\EVOLVE\Desktop
OutputBaseFilename=Instalador_Broken_v17_0
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Dirs]
Name: "{app}"; Permissions: users-full
Name: "{app}\plugins"; Permissions: users-full

[Files]
; --- 1. ARCHIVOS DEL MOTOR ---
Source: "C:\Users\EVOLVE\Desktop\cosas de emi\BROKEN\dist\BROKEN_INTERPRETER\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs; Permissions: users-full
Source: "C:\Users\EVOLVE\Desktop\cosas de emi\BROKEN\idle\dist\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs; Permissions: users-full

; --- 2. RECURSOS Y PLUGINS ---
Source: "C:\Users\EVOLVE\Desktop\cosas de emi\BROKEN\plugins\*"; DestDir: "{app}\plugins"; Flags: ignoreversion recursesubdirs createallsubdirs; Permissions: users-full
Source: "C:\Users\EVOLVE\Desktop\cosas de emi\BROKEN\LICESIA.txt"; DestDir: "{app}"; Flags: ignoreversion; Permissions: users-full

; --- INSTALADOR DE PYTHON ---
Source: "C:\Users\EVOLVE\Desktop\cosas de emi\BROKEN\Codigo Fuente\recursos\python-3.12-installer.exe"; DestDir: "{tmp}"; Flags: deleteafterinstall

[Registry]
Root: HKA; Subkey: "Software\Classes\{#MyAppAssocExt}"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}"; Flags: uninsdeletevalue
Root: HKA; Subkey: "Software\Classes\{#MyAppAssocKey}"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocName}"; Flags: uninsdeletekey
Root: HKA; Subkey: "Software\Classes\{#MyAppAssocKey}\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\{#MyAppExeName},0"
Root: HKA; Subkey: "Software\Classes\{#MyAppAssocKey}\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" ""%1"""
Root: HKLM; Subkey: "SYSTEM\CurrentControlSet\Control\Session Manager\Environment"; ValueType: expandsz; ValueName: "BROKEN_PATH"; ValueData: "{app}"

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyIDLEExeName}"
Name: "{autodesktop}\{#MyAppName} IDLE"; Filename: "{app}\{#MyIDLEExeName}"

[Tasks]
Name: "installpython"; Description: "Instalar Python 3.12 (Recomendado si no lo tienes)"; GroupDescription: "Dependencias:"; Flags: checkedonce

[Run]
Filename: "{tmp}\python-3.12-installer.exe"; Parameters: "/quiet InstallAllUsers=1 PrependPath=1"; StatusMsg: "Instalando Python 3.12... esto puede tardar un minuto."; Tasks: installpython; Check: NeedsPython
Filename: "{app}\{#MyIDLEExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
function NeedsPython(): Boolean;
var
  ResultCode: Integer;
begin
  if Exec('cmd.exe', '/c python --version', '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
  begin
    Result := (ResultCode <> 0);
  end
  else
    Result := True;
end;