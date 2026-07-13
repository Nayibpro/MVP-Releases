#define MyAppName "MVP"
#define MyAppVersion "2.0.0"
#define MyAppPublisher "Nayib C."
#define MyAppExeName "MVP.exe"

[Setup]
AppId={{54B54980-5C0C-4E9C-88DB-2D953BC2F42B}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL=https://github.com/
AppSupportURL=https://github.com/

DefaultDirName={autopf}\MVP
DefaultGroupName=MVP
DisableProgramGroupPage=yes
AllowNoIcons=yes

OutputDir=installer
OutputBaseFilename=MVP-Setup
SetupIconFile=app\resources\icons\mvp.ico

Compression=lzma2
SolidCompression=yes
WizardStyle=modern

ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=admin

UninstallDisplayName=MVP
UninstallDisplayIcon={app}\MVP.exe
CloseApplications=yes
RestartApplications=no

VersionInfoVersion={#MyAppVersion}
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription=MVP - Centro de conocimiento técnico
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}
VersionInfoCopyright=Copyright (C) 2026 Nayib C.

[Files]
Source: "dist\MVP\*"; \
    DestDir: "{app}"; \
    Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\MVP"; \
    Filename: "{app}\MVP.exe"; \
    WorkingDir: "{app}"

Name: "{autodesktop}\MVP"; \
    Filename: "{app}\MVP.exe"; \
    WorkingDir: "{app}"; \
    Tasks: desktopicon

[Tasks]
Name: "desktopicon"; \
    Description: "Crear un acceso directo en el escritorio"; \
    GroupDescription: "Accesos directos:"; \
    Flags: unchecked

[Run]
Filename: "{app}\MVP.exe"; \
    Description: "Abrir MVP"; \
    Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
