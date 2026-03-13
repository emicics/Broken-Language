; -------------------------------------------------------------------------
; SCRIPT DEFINITIVO - BROKEN LANGUAGE v15.3 (FORZADO 64-BITS)
; -------------------------------------------------------------------------

#define MyAppName "Broken Language"
#define MyAppVersion "15.3"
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

; CAMBIO CLAVE: Usamos {commonpf64} para forzar C:\Program Files
DefaultDirName={commonpf64}\{#MyAppName}

UninstallDisplayIcon={app}\{#MyIDLEExeName}
ChangesAssociations=yes
DisableProgramGroupPage=yes
PrivilegesRequired=admin

; Esto le dice a Windows: "Este programa es de 64 bits, no me metas en x86"
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

LicenseFile=C:\Users\EVOLVE\Desktop\BROKEN\LICESIA.txt
OutputDir=C:\Users\EVOLVE\Desktop
OutputBaseFilename=Instalador_Broken_v15_3
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Dirs]
Name: "{app}"; Permissions: users-full
Name: "{app}\plugins"; Permissions: users-full

[Files]
; --- 1. ARCHIVOS DEL INTÉRPRETE (Directo desde dist) ---
Source: "C:\Users\EVOLVE\Desktop\BROKEN\dist\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs; Permissions: users-full

; --- 2. ARCHIVOS DEL IDLE (Desde tu subcarpeta idle\dist) ---
Source: "C:\Users\EVOLVE\Desktop\BROKEN\idle\dist\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs; Permissions: users-full

; --- 3. RECURSOS Y PLUGINS ---
Source: "C:\Users\EVOLVE\Desktop\BROKEN\plugins\*"; DestDir: "{app}\plugins"; Flags: ignoreversion recursesubdirs createallsubdirs; Permissions: users-full
Source: "C:\Users\EVOLVE\Desktop\BROKEN\LEEME.txt"; DestDir: "{app}"; Flags: ignoreversion; Permissions: users-full

[Registry]
Root: HKA; Subkey: "Software\Classes\{#MyAppAssocExt}"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}"; Flags: uninsdeletevalue
Root: HKA; Subkey: "Software\Classes\{#MyAppAssocKey}"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocName}"; Flags: uninsdeletekey
Root: HKA; Subkey: "Software\Classes\{#MyAppAssocKey}\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\{#MyAppExeName},0"
Root: HKA; Subkey: "Software\Classes\{#MyAppAssocKey}\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" ""%1"""

Root: HKLM; Subkey: "SYSTEM\CurrentControlSet\Control\Session Manager\Environment"; ValueType: expandsz; ValueName: "BROKEN_PATH"; ValueData: "{app}"

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyIDLEExeName}"
Name: "{autodesktop}\{#MyAppName} IDLE"; Filename: "{app}\{#MyIDLEExeName}"

[Run]
Filename: "{app}\{#MyIDLEExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent