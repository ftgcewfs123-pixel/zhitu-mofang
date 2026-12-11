#define AppName "智图魔方"
#define AppVersion "0.1.1"
#ifndef AppRoot
  #define AppRoot "portable-cpu"
#endif

[Setup]
AppId={{8F3E2A1C-6B74-4D19-9C55-2A7E0B4F91D2}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=智图魔方
DefaultDirName={localappdata}\ZhituMofang
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=dist-setup
OutputBaseFilename=zhitu-mofang-setup-{#AppVersion}
SetupIconFile=assets\brand\icon.ico
UninstallDisplayIcon={app}\智图魔方.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
CloseApplications=no

[Languages]
Name: "chinesesimp"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[Files]
Source: "{#AppRoot}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\智图魔方.exe"; WorkingDir: "{app}"; IconFilename: "{app}\assets\brand\icon.ico"
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\智图魔方.exe"; WorkingDir: "{app}"; IconFilename: "{app}\assets\brand\icon.ico"

[Run]
Filename: "{app}\智图魔方.exe"; Description: "启动 {#AppName}"; Flags: nowait postinstall skipifsilent
