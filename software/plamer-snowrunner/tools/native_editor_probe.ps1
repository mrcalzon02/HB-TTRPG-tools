param([Parameter(Mandatory=$true)][string]$ReportDir)
$ErrorActionPreference='Stop'
if($env:RUNNER_NAME -cne 'OLD-CORE30-homebrew' -or $env:GITHUB_REPOSITORY -cne 'mrcalzon02/Dens-Mortis' -or $env:GITHUB_REF -cne 'refs/heads/main' -or [Diagnostics.Process]::GetCurrentProcess().SessionId -eq 0){throw 'Untrusted headed runner context'}
$meta=Get-Content -LiteralPath (Join-Path $ReportDir 'reference.json') -Raw | ConvertFrom-Json
$exe=[string]$meta.editor_path
if($meta.build_id -cne '26218478' -or [IO.Path]::GetFileName($exe) -cne 'SnowRunnerEditor.exe' -or -not(Test-Path -LiteralPath $exe -PathType Leaf)){throw 'Editor path not qualified'}
$session=[Diagnostics.Process]::GetCurrentProcess().SessionId
$existing=@(Get-Process -Name SnowRunnerEditor -ErrorAction SilentlyContinue)
$launched=$false
if($existing.Count -gt 1){throw 'Multiple editor processes; no action'}
if($existing.Count -eq 1){
    $p=$existing[0]
    if($p.SessionId -ne $session -or $p.Path -ine $exe){throw 'Existing editor not qualified'}
}else{
    $p=Start-Process -FilePath $exe -WorkingDirectory ([IO.Path]::GetDirectoryName($exe)) -PassThru
    $launched=$true
}
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes,System.Drawing
Add-Type -ReferencedAssemblies 'System.Drawing.dll' -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
public static class PlamerEditorWin {
 [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left,Top,Right,Bottom; }
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
 [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h,IntPtr dc,uint flags);
 [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h,out uint pid);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int n);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint flags,uint dx,uint dy,uint data,UIntPtr extra);
 [StructLayout(LayoutKind.Sequential)] public struct POINT {public int X,Y;}
 [DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(POINT p);
 public sealed class CaptureResult { public int Width, Height; public string Jpeg; }
 public static CaptureResult Capture(IntPtr h, string path) {
   RECT r; if(!GetWindowRect(h,out r)) return null;
   int w=r.Right-r.Left, height=r.Bottom-r.Top;
   if(w<100 || height<100 || w>5000 || height>3000) return null;
   using(var bmp=new Bitmap(w,height)) {
     using(var g=Graphics.FromImage(bmp)) {
       IntPtr dc=g.GetHdc(); bool ok; try { ok=PrintWindow(h,dc,2); } finally {g.ReleaseHdc(dc);}
       if(!ok) return null;
     }
     bmp.Save(path,ImageFormat.Png);
     double scale=Math.Min(1.0,900.0/Math.Max(w,height));
     using(var thumb=new Bitmap(bmp,Math.Max(1,(int)(w*scale)),Math.Max(1,(int)(height*scale))))
     using(var ms=new MemoryStream()) {
       thumb.Save(ms,ImageFormat.Jpeg);
       return new CaptureResult {Width=w,Height=height,Jpeg=ms.Length<=120000 ? Convert.ToBase64String(ms.ToArray()) : null};
     }
   }
 }
}
'@
$handle=[IntPtr]::Zero
for($i=0;$i -lt 90;$i++){
    Start-Sleep -Seconds 1
    $p.Refresh()
    if($p.HasExited){throw 'Editor exited before window acquisition'}
    $handle=$p.MainWindowHandle
    if($handle.ToInt64() -ne 0 -and $p.MainWindowTitle){break}
}
if($handle.ToInt64() -eq 0){throw 'No native editor window'}
Write-Host ('PLAMER_E02_NATIVE_HWND '+$handle.ToInt64())
$root=[System.Windows.Automation.AutomationElement]::FromHandle($handle)
function Read-EditorTree {
    param([System.Windows.Automation.AutomationElement]$Root)
    $all=$Root.FindAll([System.Windows.Automation.TreeScope]::Descendants,[System.Windows.Automation.Condition]::TrueCondition)
    $records=@()
    foreach($el in $all){
        if($records.Count -ge 500){break}
        try {
            $c=$el.Current
            $name=[string]$c.Name
            if($name.Length -gt 140){$name=$name.Substring(0,140)}
            $r=$c.BoundingRectangle
            $records+=@{name=$name;type=$c.ControlType.ProgrammaticName;automation_id=[string]$c.AutomationId;class=[string]$c.ClassName;offscreen=$c.IsOffscreen;enabled=$c.IsEnabled;x=$r.X;y=$r.Y;width=$r.Width;height=$r.Height}
        }catch{}
    }
    return $records
}
function Capture-Editor {
    param([IntPtr]$H,[string]$Name)
    $path=Join-Path $ReportDir ($Name+'.png')
    try {
        $c=[PlamerEditorWin]::Capture($H,$path)
        if($null -eq $c){Write-Host ('PLAMER_CAPTURE_UNAVAILABLE '+$Name);return $null}
        if($c.Jpeg){Write-Host ('PLAMER_EDITOR_JPEG '+$Name+' '+$c.Jpeg)}
        return @{file=($Name+'.png');sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash;width=$c.Width;height=$c.Height}
    }catch{
        Write-Host ('PLAMER_CAPTURE_ERROR '+$_.Exception.Message)
        return $null
    }
}
Write-Host 'PLAMER_E02_NATIVE_READ_TREE'
$tree=@(Read-EditorTree $root)
Write-Host ('PLAMER_EDITOR_TREE '+(@($tree|Where-Object {-not $_.offscreen -and $_.name}|Select-Object -First 100)|ConvertTo-Json -Depth 6 -Compress))
Write-Host 'PLAMER_E02_NATIVE_CAPTURE'
$screenshot=Capture-Editor $handle 'editor-start'
$receipt=[ordered]@{schema='plamer.e02a.native-probe.v1';status='native-window-observed';launched=$launched;pid=$p.Id;session=$session;title=$p.MainWindowTitle;control_count=$tree.Count;controls=$tree;screenshot=$screenshot;fixture_created=$false;input_sent=$false}
# Only open the documented New Terrain menu when this job launched the editor
# and the exact prebuild node is unambiguously exposed by native UI Automation.
# Do not click arbitrary coordinates or change an existing operator session.
if($launched){
    $cond=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty,'prebuild')
    $els=$root.FindAll([System.Windows.Automation.TreeScope]::Descendants,$cond)
    $valid=@()
    foreach($el in $els){
        if($el.Current.ControlType -eq [System.Windows.Automation.ControlType]::TreeItem -and $el.Current.IsEnabled -and -not $el.Current.IsOffscreen){$valid+=,$el}
    }
    if($valid.Count -eq 1){
        [PlamerEditorWin]::ShowWindow($handle,9)|Out-Null
        [PlamerEditorWin]::SetForegroundWindow($handle)|Out-Null
        Start-Sleep -Milliseconds 350
        $fg=[PlamerEditorWin]::GetForegroundWindow();$fgpid=[uint32]0
        [PlamerEditorWin]::GetWindowThreadProcessId($fg,[ref]$fgpid)|Out-Null
        $rect=$valid[0].Current.BoundingRectangle
        $pt=New-Object PlamerEditorWin+POINT
        $pt.X=[int]($rect.X+$rect.Width/2);$pt.Y=[int]($rect.Y+$rect.Height/2)
        $under=[PlamerEditorWin]::WindowFromPoint($pt);$underpid=[uint32]0
        [PlamerEditorWin]::GetWindowThreadProcessId($under,[ref]$underpid)|Out-Null
        if($fgpid -eq $p.Id -and $underpid -eq $p.Id -and [double]$rect.Width -gt 0 -and [double]$rect.Height -gt 0){
            [PlamerEditorWin]::SetCursorPos($pt.X,$pt.Y)|Out-Null
            [PlamerEditorWin]::mouse_event(8,0,0,0,[UIntPtr]::Zero)
            [PlamerEditorWin]::mouse_event(16,0,0,0,[UIntPtr]::Zero)
            Start-Sleep -Milliseconds 700
            $receipt.input_sent=$true
            $receipt.context_menu=@(Read-EditorTree $root)
            $receipt.context_screenshot=Capture-Editor $handle 'editor-prebuild-menu'
            # UIA invoke only, with exact menu-item name and no confirmation click.
            $mcond=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty,'New Terrain')
            $menu=$root.FindAll([System.Windows.Automation.TreeScope]::Descendants,$mcond)
            if($menu.Count -eq 1 -and $menu[0].Current.ControlType -eq [System.Windows.Automation.ControlType]::MenuItem){
                $pat=$null
                if($menu[0].TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern,[ref]$pat)){
                    $pat.Invoke()
                    Start-Sleep -Seconds 2
                    $receipt.status='new-terrain-command-invoked-dialog-unverified'
                    $receipt.after_invoke=@(Read-EditorTree $root)
                    $receipt.dialog_screenshot=Capture-Editor $handle 'editor-new-terrain'
                }
            }
        }
    }
}
$receipt | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $ReportDir 'native.json') -Encoding UTF8
# Report only actual editor window metadata and visible controls, not the desktop.
$summary=[ordered]@{status=$receipt.status;launched=$launched;pid=$p.Id;session=$session;title=$receipt.title;control_count=$tree.Count;fixture_created=$false;input_sent=$receipt.input_sent;screenshot=$receipt.screenshot;visible_controls=@($tree|Where-Object {-not $_.offscreen -and $_.name}|Select-Object -First 60)}
if($receipt.context_menu){$summary.context_controls=@($receipt.context_menu|Where-Object {-not $_.offscreen -and $_.name}|Select-Object -First 60)}
if($receipt.after_invoke){$summary.after_invoke=@($receipt.after_invoke|Where-Object {-not $_.offscreen -and $_.name}|Select-Object -First 80)}
Write-Host ('PLAMER_E02A_NATIVE '+($summary|ConvertTo-Json -Depth 10 -Compress))
Write-Host ('PLAMER_E02A_NATIVE_HASH '+(Get-FileHash -LiteralPath (Join-Path $ReportDir 'native.json') -Algorithm SHA256).Hash)
# Leave the editor in the observed state. Never kill, save or close an owner's editor.
