; ES: Instalador gráfico autocontenido de VINOVA PRO DEMO para Windows x64.
; EN: Self-contained graphical VINOVA PRO DEMO installer for Windows x64.

#ifndef StageDir
  #error StageDir must be provided to ISCC
#endif
#ifndef OutputDir
  #error OutputDir must be provided to ISCC
#endif

[Setup]
AppId={{B031A466-5E90-4AF8-8F61-916B685FF18A}
AppName=VINOVA PRO DEMO
AppVersion=2.0.0-F18
AppPublisher=VINOVA PRO
AppPublisherURL=https://github.com/Tokyogh/vinova-concesionarias
AppSupportURL=https://github.com/Tokyogh/vinova-concesionarias
DefaultDirName={localappdata}\Programs\VINOVA PRO Demo
DefaultGroupName=VINOVA PRO DEMO
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
ExtraDiskSpaceRequired=2147483648
OutputDir={#OutputDir}
OutputBaseFilename=VINOVA-PRO-DEMO-Setup
SetupIconFile={#StageDir}\assets\vinova-demo.ico
UninstallDisplayIcon={app}\assets\vinova-demo.ico
WizardSmallImageFile={#StageDir}\assets\vinova-wizard-small.png
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ShowLanguageDialog=no
LanguageDetectionMethod=uilanguage
CloseApplications=yes
RestartApplications=no
UsePreviousAppDir=yes
UsePreviousGroup=yes
VersionInfoVersion=2.0.0.18
VersionInfoCompany=VINOVA PRO
VersionInfoDescription=Instalador offline de demostración VINOVA PRO
VersionInfoProductName=VINOVA PRO DEMO
VersionInfoProductVersion=2.0.0.18

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Files]
Source: "{#StageDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Iniciar VINOVA PRO DEMO"; Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoLogo -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""{app}\launcher\Start-VinovaDemo.ps1"""; WorkingDir: "{app}"
Name: "{group}\Cerrar VINOVA PRO DEMO"; Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoLogo -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""{app}\launcher\Stop-VinovaDemo.ps1"""; WorkingDir: "{app}"
Name: "{group}\Verificar VINOVA PRO DEMO"; Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoLogo -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""{app}\launcher\Verify-VinovaDemo.ps1"""; WorkingDir: "{app}"
Name: "{group}\Credenciales de demostración"; Filename: "{sys}\notepad.exe"; Parameters: """{localappdata}\VINOVA PRO Demo\CREDENCIALES-DEMO.txt"""
Name: "{group}\LEEME PRIMERO"; Filename: "{app}\LEEME-PRIMERO.md"
Name: "{group}\Manual de presentación"; Filename: "{app}\MANUAL-PRESENTACION.md"
Name: "{autodesktop}\VINOVA PRO DEMO"; Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoLogo -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""{app}\launcher\Start-VinovaDemo.ps1"""; WorkingDir: "{app}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Crear un acceso directo en el escritorio"; GroupDescription: "Accesos directos:"; Flags: checkedonce

[Run]
Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoLogo -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""{app}\launcher\Start-VinovaDemo.ps1"""; Description: "Abrir VINOVA PRO DEMO"; Flags: postinstall skipifsilent nowait

[UninstallRun]
Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoLogo -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""{app}\launcher\Stop-VinovaDemo.ps1"" -Quiet"; Flags: runhidden waituntilterminated; RunOnceId: "StopVinovaDemo"

[UninstallDelete]
; ES: La inicialización crea este directorio temporal después de instalar.
; EN: Initialization creates this temporary directory after installation.
Type: dirifempty; Name: "{app}\app\private"
Type: dirifempty; Name: "{app}\app"

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
var
  ResultCode: Integer;
  PowerShellPath: String;
  ScriptPath: String;
begin
  if CurStep = ssPostInstall then
  begin
    PowerShellPath := ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe');
    ScriptPath := ExpandConstant('{app}\launcher\Install-VinovaDemo.ps1');
    WizardForm.StatusLabel.Caption := 'Inicializando y verificando VINOVA PRO DEMO...';
    if (not Exec(PowerShellPath,
      '-NoLogo -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "' + ScriptPath + '"',
      ExpandConstant('{app}'), SW_HIDE, ewWaitUntilTerminated, ResultCode)) or (ResultCode <> 0) then
    begin
      RaiseException('VINOVA PRO DEMO no superó la inicialización y prueba de arranque. Revise los registros locales antes de reintentar.');
    end;
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  DataRoot: String;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    DataRoot := ExpandConstant('{localappdata}\VINOVA PRO Demo');
    if MsgBox('La desinstalación terminó. ¿Desea eliminar también la base y los datos sintéticos de demostración?',
      mbConfirmation, MB_YESNO) = IDYES then
    begin
      DelTree(DataRoot, True, True, True);
    end;
  end;
end;
