#ifndef BundleDir
  #error BundleDir must identify the PyInstaller folder
#endif
#ifndef OutputDir
  #error OutputDir must identify the release output folder
#endif

[Setup]
AppId={{439C08E4-B0C5-496D-A870-7E114847106D}
AppName=Room Signal
AppVersion=5.0.0
AppPublisher=Room Signal Project
DefaultDirName={code:GetDefaultDir}
DefaultGroupName=Room Signal
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir={#OutputDir}
OutputBaseFilename=RoomSignal-5.0.0-windows-x64-Setup
Compression=lzma2/fast
SolidCompression=yes
SetupIconFile=room_signal.ico
UninstallDisplayIcon={app}\RoomSignal.exe
WizardStyle=modern
LanguageDetectionMethod=none
UsePreviousLanguage=no
ShowLanguageDialog=yes
CloseApplications=no
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "chinesesimp"; MessagesFile: "ChineseSimplified.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:DesktopShortcut}"; Flags: unchecked

[CustomMessages]
english.DesktopShortcut=Create a desktop shortcut
chinesesimp.DesktopShortcut=创建桌面快捷方式
english.LaunchProgram=Start Room Signal
chinesesimp.LaunchProgram=启动 Room Signal

[Files]
Source: "{#BundleDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Room Signal"; Filename: "{app}\RoomSignal.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\Room Signal"; Filename: "{app}\RoomSignal.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\RoomSignal.exe"; Description: "{cm:LaunchProgram}"; Flags: nowait postinstall skipifsilent

[Code]
function GetDefaultDir(Param: String): String;
begin
  if DirExists('E:\') then
    Result := 'E:\信号与系统\RoomSignal'
  else
    Result := ExpandConstant('{localappdata}\Programs\RoomSignal');
end;
