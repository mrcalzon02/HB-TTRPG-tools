param([Parameter(Mandatory=$true)][string]$ReportDir,[ValidateSet('menu','dialog')][string]$Stage='menu')
$ErrorActionPreference='Stop'
if($env:RUNNER_NAME -cne 'OLD-CORE30-homebrew' -or $env:COMPUTERNAME -cne 'OLD-CORE30' -or $env:GITHUB_REPOSITORY -cne 'mrcalzon02/Dens-Mortis' -or $env:GITHUB_REF -cne 'refs/heads/main' -or [Diagnostics.Process]::GetCurrentProcess().SessionId -eq 0){throw 'Unauthorized host or session'}
$meta=Get-Content -LiteralPath (Join-Path $ReportDir 'reference.json') -Raw | ConvertFrom-Json
$exe=[string]$meta.editor_path
if($meta.build_id -cne '26218478' -or [IO.Path]::GetFileName($exe) -cne 'SnowRunnerEditor.exe' -or -not(Test-Path -LiteralPath $exe -PathType Leaf)){throw 'Editor path not qualified'}
if(@(Get-Process -Name SnowRunnerEditor -ErrorAction SilentlyContinue).Count){throw 'An existing editor is open; no interaction permitted'}
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes,System.Drawing
Add-Type -ReferencedAssemblies 'System.Drawing.dll','Accessibility.dll' -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using Accessibility;
public static class FixtureUI {
 [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left,Top,Right,Bottom; public int Width {get{return Right-Left;}} public int Height {get{return Bottom-Top;}} }
 [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X,Y; }
 public delegate bool EnumProc(IntPtr h,IntPtr l);
 [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr h,EnumProc cb,IntPtr l);
 [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb,IntPtr l);
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll")] public static extern bool IsWindowEnabled(IntPtr h);
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h,out RECT r);
 [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h,IntPtr dc,uint flags);
 [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(POINT p);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h,out uint pid);
 [DllImport("user32.dll")] public static extern void mouse_event(uint flags,uint dx,uint dy,uint data,UIntPtr extra);
 [DllImport("user32.dll")] public static extern IntPtr GetAncestor(IntPtr h,uint flags);
 [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h,StringBuilder s,int n);
 [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h,StringBuilder s,int n);
 [DllImport("oleacc.dll")] static extern int AccessibleObjectFromPoint(POINT p,[MarshalAs(UnmanagedType.Interface)] out IAccessible a,[MarshalAs(UnmanagedType.Struct)] out object child);
 public class Win { public long Hwnd; public string ClassName,Title; public int X,Y,W,H; public bool Visible,Enabled; }
 public static uint Pid(IntPtr h){uint p; GetWindowThreadProcessId(h,out p);return p;}
 public static RECT Bounds(IntPtr h){RECT r;if(!GetWindowRect(h,out r))throw new Exception("window rect unavailable");return r;}
 public static string ClassName(IntPtr h){var s=new StringBuilder(256);GetClassName(h,s,256);return s.ToString();}
 public static string Title(IntPtr h){var s=new StringBuilder(256);GetWindowText(h,s,256);return s.ToString();}
 static Win Record(IntPtr h){RECT r=Bounds(h);return new Win{Hwnd=h.ToInt64(),ClassName=ClassName(h),Title=Title(h),X=r.Left,Y=r.Top,W=r.Width,H=r.Height,Visible=IsWindowVisible(h),Enabled=IsWindowEnabled(h)};}
 public static Win[] Children(IntPtr h){var a=new List<Win>();EnumChildWindows(h,(x,l)=>{if(a.Count<500)a.Add(Record(x));return true;},IntPtr.Zero);return a.ToArray();}
 public static Win[] Tops(uint p){var a=new List<Win>();EnumWindows((x,l)=>{if(Pid(x)==p&&IsWindowVisible(x)&&a.Count<40)a.Add(Record(x));return true;},IntPtr.Zero);return a.ToArray();}
 public static string AccessibleName(int x,int y){try{IAccessible a;object child;var point=new POINT{X=x,Y=y};if(AccessibleObjectFromPoint(point,out a,out child)==0&&a!=null)return a.get_accName(child); }catch{}return null;}
 public static bool Click(uint p,int x,int y,bool right){if(Pid(GetForegroundWindow())!=p||Pid(WindowFromPoint(new POINT{X=x,Y=y}))!=p)return false;if(!SetCursorPos(x,y))return false;mouse_event(right?8u:2u,0,0,0,UIntPtr.Zero);mouse_event(right?16u:4u,0,0,0,UIntPtr.Zero);return true;}
 public class Shot { public int Width,Height; public string Jpeg; }
 public static Shot Capture(IntPtr h,string path,bool screen){
   RECT r=Bounds(h);int w=r.Width,ht=r.Height;if(w<20||ht<20||w>5000||ht>3000)return null;
   if(screen&&Pid(GetForegroundWindow())!=Pid(h))return null;
   using(var bmp=new Bitmap(w,ht)){
     using(var g=Graphics.FromImage(bmp)){
       if(screen)g.CopyFromScreen(r.Left,r.Top,0,0,new Size(w,ht));
       else{IntPtr dc=g.GetHdc();bool ok;try{ok=PrintWindow(h,dc,2);}finally{g.ReleaseHdc(dc);}if(!ok)return null;}
     }
     bmp.Save(path,ImageFormat.Png);
     double scale=Math.Min(1.0,1000.0/Math.Max(w,ht));
     using(var thumb=new Bitmap(bmp,Math.Max(1,(int)(w*scale)),Math.Max(1,(int)(ht*scale))))using(var ms=new MemoryStream()){
       thumb.Save(ms,ImageFormat.Jpeg);return new Shot{Width=w,Height=ht,Jpeg=ms.Length<=150000?Convert.ToBase64String(ms.ToArray()):null};
     }
   }
 }
}
'@
$p=Start-Process -FilePath $exe -WorkingDirectory ([IO.Path]::GetDirectoryName($exe)) -PassThru
$h=[IntPtr]::Zero
for($i=0;$i -lt 90;$i++){Start-Sleep -Seconds 1;$p.Refresh();if($p.HasExited){throw 'Editor exited'};$h=$p.MainWindowHandle;if($h.ToInt64() -ne 0 -and $p.MainWindowTitle -match '^Untitled - SnowRunner'){break}}
if($h.ToInt64() -eq 0 -or $p.MainWindowTitle -notmatch '^Untitled - SnowRunner'){throw 'Expected a fresh untitled editor'}
$epid=[uint32]$p.Id
[FixtureUI]::SetForegroundWindow($h)|Out-Null
Start-Sleep -Milliseconds 650
function Shot([IntPtr]$win,[string]$name,[bool]$screen=$false){
 $path=Join-Path $ReportDir ($name+'.png')
 try{$s=[FixtureUI]::Capture($win,$path,$screen);if($null -eq $s){return $null}
 if($s.Jpeg){Write-Host ('PLAMER_E02B_JPEG '+$name+' '+$s.Jpeg)}
 return @{file=$name+'.png';width=$s.Width;height=$s.Height;sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash}
 }catch{Write-Host ('CAPTURE_ERROR '+$_.Exception.Message);return $null}
}
function UIList([IntPtr]$win){
 try{
 $root=[System.Windows.Automation.AutomationElement]::FromHandle($win)
 $items=$root.FindAll([System.Windows.Automation.TreeScope]::Descendants,[System.Windows.Automation.Condition]::TrueCondition)
 $rows=@()
 foreach($el in $items){if($rows.Count -ge 300){break};try{$c=$el.Current;$r=$c.BoundingRectangle;$rows+=@{name=$c.Name;id=$c.AutomationId;type=$c.ControlType.ProgrammaticName;class=$c.ClassName;offscreen=$c.IsOffscreen;enabled=$c.IsEnabled;x=$r.X;y=$r.Y;width=$r.Width;height=$r.Height}}catch{}}
 return $rows
 }catch{return @()}
}
$receipt=[ordered]@{schema='plamer.e02b.fixture-interaction.v1';stage=$Stage;status='editor-launched';pid=$epid;fixture_created=$false;input_sent=$false;initial=Shot $h 'fixture-initial';windows=@([FixtureUI]::Children($h));uia=@(UIList $h)}
try{
 $bounds=[FixtureUI]::Bounds($h)
 # The location is from the verified E02a capture: 1828x1096, File View
 # 300 px wide, prebuild label on its second tree row. Prefer MSAA identity.
 $panes=@($receipt.uia|Where-Object {$_.name -ceq 'File View' -and $_.id -ceq '133' -and -not $_.offscreen -and $_.enabled})
 if($panes.Count -ne 1){$receipt.status='blocked-file-view-not-unique';return}
 $pane=$panes[0]
 $x=[int]($pane.x+48);$y=[int]($pane.y+59)
 $hit=[FixtureUI]::WindowFromPoint((New-Object FixtureUI+POINT -Property @{X=$x;Y=$y}))
 $msaa=[FixtureUI]::AccessibleName($x,$y)
 $receipt.tree_target=@{x=$x;y=$y;name=$msaa;class=[FixtureUI]::ClassName($hit);pane=$pane;window_width=$bounds.Width;window_height=$bounds.Height}
 if($msaa -cne 'prebuild'){
   # Only use the exact previously reviewed layout, not a generic coordinate.
   if($bounds.Width -ne 1828 -or $bounds.Height -ne 1096 -or $pane.width -ne 300 -or $pane.height -ne 989 -or ($pane.x-$bounds.Left) -lt 8 -or ($pane.x-$bounds.Left) -gt 25 -or ($pane.y-$bounds.Top) -lt 80 -or ($pane.y-$bounds.Top) -gt 110){$receipt.status='blocked-layout-not-matched';return}
 }
 if([FixtureUI]::Pid($hit) -ne $epid -or -not [FixtureUI]::Click($epid,$x,$y,$true)){$receipt.status='blocked-foreground-or-target';return}
 $receipt.input_sent=$true
 Start-Sleep -Milliseconds 850
 $receipt.status='prebuild-menu-observed'
 $receipt.menu_shot=Shot $h 'fixture-menu' $true
 $receipt.menu_windows=@([FixtureUI]::Tops($epid))
 $receipt.menu_uia=@(UIList $h)
 foreach($w in $receipt.menu_windows){
   if($w.Hwnd -eq $h.ToInt64()){continue}
   $receipt.menu_uia+=@(UIList ([IntPtr]$w.Hwnd))
 }
 $items=@($receipt.menu_uia|Where-Object {$_.name -match '^New Terrain(?:\.\.\.)?$' -and $_.enabled -and -not $_.offscreen -and $_.width -gt 0 -and $_.height -gt 0})
 if($Stage -eq 'dialog' -and $items.Count -eq 1){
    $item=$items[0];$mx=[int]($item.x+$item.width/2);$my=[int]($item.y+$item.height/2)
    if([FixtureUI]::Click($epid,$mx,$my,$false)){
      Start-Sleep -Seconds 2
      $receipt.status='new-terrain-dialog-probed'
      $receipt.dialog_windows=@([FixtureUI]::Tops($epid))
      $receipt.dialog_uia=@()
      foreach($w in $receipt.dialog_windows){$receipt.dialog_uia+=@(UIList ([IntPtr]$w.Hwnd))}
      $receipt.dialog_shot=Shot $h 'fixture-dialog' $true
    }
 }
}finally{
 $receipt|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $ReportDir 'fixture-probe.json') -Encoding UTF8
 Write-Host ('PLAMER_E02B_PROBE '+($receipt|ConvertTo-Json -Depth 12 -Compress))
 Write-Host ('PLAMER_E02B_RECEIPT_HASH '+(Get-FileHash -LiteralPath (Join-Path $ReportDir 'fixture-probe.json') -Algorithm SHA256).Hash)
}
