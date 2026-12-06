param([Parameter(Mandatory=$true)][string]$ReportDir,[ValidateSet('menu','dialog','create')][string]$Stage='create',[ValidateSet(18,52)][int]$Blocks=18)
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
 [DllImport("user32.dll")] static extern int GetDlgCtrlID(IntPtr h);
 [DllImport("user32.dll",CharSet=CharSet.Unicode,EntryPoint="SendMessageTimeoutW",SetLastError=true)] static extern IntPtr SendTextTimeout(IntPtr h,uint m,IntPtr w,string l,uint flags,uint timeout,out UIntPtr result);
 [DllImport("user32.dll",CharSet=CharSet.Unicode,EntryPoint="SendMessageTimeoutW",SetLastError=true)] static extern IntPtr GetTextTimeout(IntPtr h,uint m,IntPtr w,StringBuilder l,uint flags,uint timeout,out UIntPtr result);
 public class Win { public int Id; public long Hwnd; public string ClassName,Title; public int X,Y,W,H; public bool Visible,Enabled; }
 public static uint Pid(IntPtr h){uint p; GetWindowThreadProcessId(h,out p);return p;}
 public static RECT Bounds(IntPtr h){RECT r;if(!GetWindowRect(h,out r))throw new Exception("window rect unavailable");return r;}
 public static string ClassName(IntPtr h){var s=new StringBuilder(256);GetClassName(h,s,256);return s.ToString();}
 public static string Title(IntPtr h){var s=new StringBuilder(256);GetWindowText(h,s,256);return s.ToString();}
 static Win Record(IntPtr h){RECT r=Bounds(h);return new Win{Id=GetDlgCtrlID(h),Hwnd=h.ToInt64(),ClassName=ClassName(h),Title=Title(h),X=r.Left,Y=r.Top,W=r.Width,H=r.Height,Visible=IsWindowVisible(h),Enabled=IsWindowEnabled(h)};}
 public static Win[] Children(IntPtr h){var a=new List<Win>();EnumChildWindows(h,(x,l)=>{if(a.Count<500)a.Add(Record(x));return true;},IntPtr.Zero);return a.ToArray();}
 public static Win[] Tops(uint p){var a=new List<Win>();EnumWindows((x,l)=>{if(Pid(x)==p&&IsWindowVisible(x)&&a.Count<40)a.Add(Record(x));return true;},IntPtr.Zero);return a.ToArray();}
 public static string AccessibleName(int x,int y){try{IAccessible a;object child;var point=new POINT{X=x,Y=y};if(AccessibleObjectFromPoint(point,out a,out child)==0&&a!=null)return a.get_accName(child); }catch{}return null;}
 public static bool Click(uint p,int x,int y,bool right){if(Pid(GetForegroundWindow())!=p||Pid(WindowFromPoint(new POINT{X=x,Y=y}))!=p)return false;if(!SetCursorPos(x,y))return false;mouse_event(right?8u:2u,0,0,0,UIntPtr.Zero);mouse_event(right?16u:4u,0,0,0,UIntPtr.Zero);return true;}

 [StructLayout(LayoutKind.Sequential)] struct TVITEM { public uint mask;public IntPtr item;public uint state,stateMask;public IntPtr text;public int textMax,image,selectedImage,children;public IntPtr lParam; }
 [DllImport("kernel32.dll",SetLastError=true)] static extern IntPtr OpenProcess(uint access,bool inherit,uint pid);
 [DllImport("kernel32.dll",SetLastError=true)] static extern IntPtr VirtualAllocEx(IntPtr p,IntPtr address,UIntPtr size,uint allocation,uint protect);
 [DllImport("kernel32.dll",SetLastError=true)] static extern bool VirtualFreeEx(IntPtr p,IntPtr address,UIntPtr size,uint type);
 [DllImport("kernel32.dll",SetLastError=true)] static extern bool WriteProcessMemory(IntPtr p,IntPtr addr,byte[] b,UIntPtr size,out UIntPtr count);
 [DllImport("kernel32.dll",SetLastError=true)] static extern bool ReadProcessMemory(IntPtr p,IntPtr addr,byte[] b,UIntPtr size,out UIntPtr count);
 [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
 [DllImport("user32.dll",SetLastError=true)] static extern IntPtr SendMessageTimeout(IntPtr h,uint m,IntPtr w,IntPtr l,uint flags,uint timeout,out UIntPtr result);
 [DllImport("user32.dll",SetLastError=true)] static extern bool PostMessage(IntPtr h,uint m,IntPtr w,IntPtr l);
 [DllImport("user32.dll")] static extern bool ClientToScreen(IntPtr h,ref POINT p);
 [DllImport("user32.dll")] static extern int GetMenuItemCount(IntPtr m);
 [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetMenuString(IntPtr m,uint pos,StringBuilder text,int max,uint flags);
 [DllImport("user32.dll")] static extern uint GetMenuItemID(IntPtr m,int pos);
 [DllImport("user32.dll")] static extern uint GetMenuState(IntPtr m,uint pos,uint flags);
 [DllImport("user32.dll")] static extern IntPtr GetSubMenu(IntPtr m,int pos);
 public static IntPtr Msg(IntPtr h,uint m,IntPtr w,IntPtr l){UIntPtr result;if(SendMessageTimeout(h,m,w,l,2,1500,out result)==IntPtr.Zero)throw new Exception("native control message timed out or denied "+m);return new IntPtr(unchecked((long)result.ToUInt64()));}
 static byte[] Bytes<T>(T val){int n=Marshal.SizeOf(typeof(T));IntPtr p=Marshal.AllocHGlobal(n);try{Marshal.StructureToPtr(val,p,false);byte[] b=new byte[n];Marshal.Copy(p,b,0,n);return b;}finally{Marshal.FreeHGlobal(p);}}
 static void Write(IntPtr p,IntPtr dst,byte[] b){UIntPtr n;if(!WriteProcessMemory(p,dst,b,(UIntPtr)b.Length,out n)||n.ToUInt64()!=(ulong)b.Length)throw new Exception("tree control buffer write failed");}
 static byte[] Read(IntPtr p,IntPtr src,int n){var b=new byte[n];UIntPtr got;if(!ReadProcessMemory(p,src,b,(UIntPtr)n,out got)||got.ToUInt64()!=(ulong)n)throw new Exception("tree control buffer read failed");return b;}
 public class TreeEntry {public long Handle;public string Name;public int Depth;}
 static string ItemText(IntPtr t,IntPtr item,IntPtr proc,IntPtr mem){IntPtr txt=IntPtr.Add(mem,256);Write(proc,txt,new byte[1024]);var v=new TVITEM{mask=1,item=item,text=txt,textMax=512};Write(proc,mem,Bytes(v));if(Msg(t,0x113e,IntPtr.Zero,mem)==IntPtr.Zero)throw new Exception("TVM_GETITEMW failed");string result=Encoding.Unicode.GetString(Read(proc,txt,1024));int end=result.IndexOf('\0');return end<0?result:result.Substring(0,end);}
 static void Visit(IntPtr t,IntPtr item,int depth,IntPtr proc,IntPtr mem,List<TreeEntry> rows){while(item!=IntPtr.Zero&&rows.Count<100&&depth<8){rows.Add(new TreeEntry{Handle=item.ToInt64(),Name=ItemText(t,item,proc,mem),Depth=depth});Visit(t,Msg(t,0x110a,new IntPtr(4),item),depth+1,proc,mem,rows);item=Msg(t,0x110a,new IntPtr(1),item);}}
 public class TreeResult {public TreeEntry[] Items;public string Status;public int X,Y;}
 public static TreeResult TreeContext(IntPtr tree,uint pid,string label){
   if(IntPtr.Size!=8||Pid(tree)!=pid||ClassName(tree)!="SysTreeView32")throw new Exception("tree identity mismatch");
   IntPtr proc=OpenProcess(0x1038,false,pid);if(proc==IntPtr.Zero)throw new Exception("tree process access denied");
   IntPtr mem=IntPtr.Zero;
   try{
     mem=VirtualAllocEx(proc,IntPtr.Zero,(UIntPtr)4096,0x3000,4);if(mem==IntPtr.Zero)throw new Exception("tree buffer allocation failed");
     var rows=new List<TreeEntry>();Visit(tree,Msg(tree,0x110a,IntPtr.Zero,IntPtr.Zero),0,proc,mem,rows);
     var matches=rows.FindAll(x=>x.Name==label);var result=new TreeResult{Items=rows.ToArray(),Status="target-not-unique"};
     if(matches.Count!=1)return result;
     var item=new IntPtr(matches[0].Handle);
     Msg(tree,0x1114,IntPtr.Zero,item);
     Msg(tree,0x110b,new IntPtr(9),item);
     if(Msg(tree,0x110a,new IntPtr(9),IntPtr.Zero)!=item)throw new Exception("tree item selection not confirmed");
     byte[] rect=new byte[16];Array.Copy(BitConverter.GetBytes(item.ToInt64()),rect,8);Write(proc,mem,rect);
     if(Msg(tree,0x1104,new IntPtr(1),mem)==IntPtr.Zero)throw new Exception("tree item rectangle unavailable");
     rect=Read(proc,mem,16);var pt=new POINT{X=(BitConverter.ToInt32(rect,0)+BitConverter.ToInt32(rect,8))/2,Y=(BitConverter.ToInt32(rect,4)+BitConverter.ToInt32(rect,12))/2};
     if(!ClientToScreen(tree,ref pt))throw new Exception("tree coordinate conversion failed");
     result.X=pt.X;result.Y=pt.Y;
     if(Pid(WindowFromPoint(pt))!=pid){result.Status="target-occluded";return result;}
     // Target only the qualified tree; do not move the global cursor or type into another app.
     int packed=(pt.X&0xffff)|((pt.Y&0xffff)<<16);
     result.Status=PostMessage(tree,0x007b,tree,new IntPtr(packed))?"context-request-posted":"context-request-failed";
     return result;
   }finally{if(mem!=IntPtr.Zero)VirtualFreeEx(proc,mem,UIntPtr.Zero,0x8000);CloseHandle(proc);}
 }
 [DllImport("user32.dll")] static extern bool GetMenuItemRect(IntPtr h,IntPtr menu,uint item,out RECT rect);
 [DllImport("user32.dll")] static extern bool ScreenToClient(IntPtr h,ref POINT p);
 [DllImport("user32.dll")] static extern IntPtr GetParent(IntPtr h);
 [StructLayout(LayoutKind.Sequential)] struct GUITHREADINFO {public uint cbSize,flags;public IntPtr hwndActive,hwndFocus,hwndCapture,hwndMenuOwner,hwndMoveSize,hwndCaret;public RECT rcCaret;}
 [DllImport("user32.dll")] static extern bool GetGUIThreadInfo(uint thread,ref GUITHREADINFO info);
 public class MenuEntry {public uint Id,State;public string Name;public bool HasSubmenu;public long Popup;public int Index;}
 public static MenuEntry[] PopupItems(IntPtr h,uint pid){
   var rows=new List<MenuEntry>();if(Pid(h)!=pid||ClassName(h)!="#32768")return rows.ToArray();
   IntPtr menu;try{menu=Msg(h,0x01e1,IntPtr.Zero,IntPtr.Zero);}catch{return rows.ToArray();}
   if(menu==IntPtr.Zero)return rows.ToArray();int count=GetMenuItemCount(menu);
   for(int i=0;i<count&&i<100;i++){var name=new StringBuilder(256);GetMenuString(menu,(uint)i,name,256,0x400);rows.Add(new MenuEntry{Id=GetMenuItemID(menu,i),Name=name.ToString(),State=GetMenuState(menu,(uint)i,0x400),HasSubmenu=GetSubMenu(menu,i)!=IntPtr.Zero,Popup=h.ToInt64(),Index=i});}
   return rows.ToArray();
 }
 public static long MenuOwner(IntPtr popup,uint pid){
   if(Pid(popup)!=pid)return 0;uint unused;uint tid=GetWindowThreadProcessId(popup,out unused);
   var info=new GUITHREADINFO{cbSize=(uint)Marshal.SizeOf(typeof(GUITHREADINFO))};
   if(GetGUIThreadInfo(tid,ref info)&&Pid(info.hwndMenuOwner)==pid)return info.hwndMenuOwner.ToInt64();
   return 0;
 }
 public static bool InvokePopup(MenuEntry selected,uint pid){
   IntPtr pop=new IntPtr(selected.Popup);
   if(Pid(pop)!=pid||ClassName(pop)!="#32768")return false;
   var now=PopupItems(pop,pid);var matches=new List<MenuEntry>(now).FindAll(x=>x.Id==selected.Id&&x.Index==selected.Index&&x.Name==selected.Name&&!x.HasSubmenu&&(x.State&3)==0);
   if(matches.Count!=1)return false;
   IntPtr menu=Msg(pop,0x01e1,IntPtr.Zero,IntPtr.Zero);RECT r;
   if(!GetMenuItemRect(IntPtr.Zero,menu,(uint)selected.Index,out r)&&!GetMenuItemRect(pop,menu,(uint)selected.Index,out r))return false;
   var pt=new POINT{X=(r.Left+r.Right)/2,Y=(r.Top+r.Bottom)/2};RECT outer=Bounds(pop);
   if(pt.X<outer.Left||pt.X>=outer.Right||pt.Y<outer.Top||pt.Y>=outer.Bottom||Pid(WindowFromPoint(pt))!=pid||!ScreenToClient(pop,ref pt))return false;
   int packed=(pt.X&0xffff)|((pt.Y&0xffff)<<16);
   return PostMessage(pop,0x0200,IntPtr.Zero,new IntPtr(packed))&&PostMessage(pop,0x0201,new IntPtr(1),new IntPtr(packed))&&PostMessage(pop,0x0202,IntPtr.Zero,new IntPtr(packed));
 }
 public static bool InvokeClosedMenuOwner(IntPtr owner,uint pid,uint id){
   if(Pid(owner)!=pid||id==0||id==0xffffffff||!IsWindowEnabled(owner))return false;
   var cls=ClassName(owner);
   if(cls!="SysTreeView32"&&!cls.StartsWith("Afx:ControlBar")&&!cls.StartsWith("Afx:TabWnd")&&!cls.StartsWith("Afx:"))return false;
   return PostMessage(owner,0x0111,new IntPtr((long)id),IntPtr.Zero);
 }
 public static bool CancelAndInvoke(IntPtr pop,IntPtr owner,uint pid,uint id){
   if(Pid(pop)!=pid||Pid(owner)!=pid||ClassName(pop)!="#32768"||MenuOwner(pop,pid)!=owner.ToInt64()||id==0||id==0xffffffff)return false;
   if(!PostMessage(pop,0x0100,new IntPtr(27),IntPtr.Zero))return false;
   for(int i=0;i<20;i++){System.Threading.Thread.Sleep(100);if(!IsWindowVisible(pop))return PostMessage(owner,0x0111,new IntPtr((long)id),IntPtr.Zero);}
   return false;
 }

 public static string ControlText(IntPtr h,uint pid){if(Pid(h)!=pid)throw new Exception("control PID mismatch");var b=new StringBuilder(1024);UIntPtr result;if(GetTextTimeout(h,0x000d,new IntPtr(b.Capacity),b,2,1500,out result)==IntPtr.Zero)throw new Exception("control text unavailable");return b.ToString();}
 public static bool SetControlText(IntPtr h,uint pid,string value){
   if(Pid(h)!=pid||ClassName(h)!="Edit"||!IsWindowEnabled(h)||!IsWindowVisible(h)||value==null||value.Length>80)return false;
   UIntPtr result;if(SendTextTimeout(h,0x000c,IntPtr.Zero,value,2,1500,out result)==IntPtr.Zero)return false;
   return ControlText(h,pid)==value;
 }
 public class Slider {public int Id;public long Hwnd;public int X,Y,Min,Max,Position;}
 public static Slider[] DialogSliders(IntPtr dialog,uint pid){
   if(Pid(dialog)!=pid||ClassName(dialog)!="#32770"||Title(dialog)!="Create New Terrain")throw new Exception("dialog identity mismatch");
   var rows=new List<Slider>();
   foreach(var w in Children(dialog)){
     IntPtr h=new IntPtr(w.Hwnd);
     if(w.ClassName.Equals("msctls_trackbar32",StringComparison.OrdinalIgnoreCase)&&w.Visible&&w.Enabled&&Pid(h)==pid)
       rows.Add(new Slider{Id=w.Id,Hwnd=w.Hwnd,X=w.X,Y=w.Y,Min=Msg(h,0x401,IntPtr.Zero,IntPtr.Zero).ToInt32(),Max=Msg(h,0x402,IntPtr.Zero,IntPtr.Zero).ToInt32(),Position=Msg(h,0x400,IntPtr.Zero,IntPtr.Zero).ToInt32()});
   }
   rows.Sort((a,b)=>a.Y.CompareTo(b.Y));return rows.ToArray();
 }
 public static bool ConfirmTerrain(IntPtr dialog,IntPtr button,uint pid){
   if(Pid(dialog)!=pid||Pid(button)!=pid||ClassName(dialog)!="#32770"||Title(dialog)!="Create New Terrain"||GetParent(button)!=dialog||ClassName(button)!="Button"||GetDlgCtrlID(button)!=1||ControlText(button,pid)!="OK"||!IsWindowEnabled(button))return false;
   return PostMessage(dialog,0x0111,new IntPtr(1),button);
 }
 public static bool ConfirmNewScene(IntPtr dialog,uint pid){
   if(Pid(dialog)!=pid||ClassName(dialog)!="#32770"||Title(dialog)!="SnowRunner Editor")return false;
   var controls=Children(dialog);var prompts=new List<Win>();var yes=new List<Win>();var no=new List<Win>();
   foreach(var w in controls){
      if(!w.Visible||!w.Enabled||Pid(new IntPtr(w.Hwnd))!=pid)continue;
      if(w.ClassName=="Static"&&ControlText(new IntPtr(w.Hwnd),pid).Trim()=="Could not load terrain .STG file. Create it?")prompts.Add(w);
      if(w.ClassName=="Button"&&w.Id==6&&ControlText(new IntPtr(w.Hwnd),pid).Replace("&","")=="Yes")yes.Add(w);
      if(w.ClassName=="Button"&&w.Id==7&&ControlText(new IntPtr(w.Hwnd),pid).Replace("&","")=="No")no.Add(w);
   }
   if(prompts.Count!=1||yes.Count!=1||no.Count!=1)return false;
   return PostMessage(dialog,0x0111,new IntPtr(6),new IntPtr(yes[0].Hwnd));
 }
 public static string FixtureMaskWarning(IntPtr dialog,uint pid,string fixture){
   if(Pid(dialog)!=pid||ClassName(dialog)!="#32770"||Title(dialog)!="SnowRunner Editor")return null;
   if(!System.Text.RegularExpressions.Regex.IsMatch(fixture,@"^level_plamer_e03_blank_[0-9]{5,15}$"))return null;
   foreach(var w in Children(dialog)){
     if(!w.Visible||!w.Enabled||w.ClassName!="Static"||Pid(new IntPtr(w.Hwnd))!=pid)continue;
     string raw=ControlText(new IntPtr(w.Hwnd),pid);
     // This is a diagnostic-only blank fixture. Scope each acknowledgement
     // to exactly the observed material layout warning and this fixture name.
     string normalized=System.Text.RegularExpressions.Regex.Replace(raw,@"\s+","").Replace("\\","/");
     string pattern=@"^Invalidlayoutmask,file'prebuild/"+System.Text.RegularExpressions.Regex.Escape(fixture)+@"/data/[0-9]+_[0-9]+/mtrl_layout\.tga',skipped\.$";
     if(System.Text.RegularExpressions.Regex.IsMatch(normalized,pattern,System.Text.RegularExpressions.RegexOptions.IgnoreCase))return raw;
   }
   return null;
 }
 public static bool AcknowledgeFixtureMask(IntPtr dialog,uint pid,string fixture){
   if(FixtureMaskWarning(dialog,pid,fixture)==null)return false;
   var buttons=new List<Win>();
   foreach(var w in Children(dialog))if(w.Visible&&w.Enabled&&w.ClassName=="Button"&&w.Id==1&&Pid(new IntPtr(w.Hwnd))==pid&&ControlText(new IntPtr(w.Hwnd),pid).Replace("&","")=="OK")buttons.Add(w);
   return buttons.Count==1&&PostMessage(dialog,0x0111,new IntPtr(1),new IntPtr(buttons[0].Hwnd));
 }
 public static TreeEntry[] InspectTree(IntPtr tree,uint pid){
   if(IntPtr.Size!=8||Pid(tree)!=pid||ClassName(tree)!="SysTreeView32")throw new Exception("tree identity mismatch");
   IntPtr proc=OpenProcess(0x1038,false,pid);if(proc==IntPtr.Zero)throw new Exception("tree process access denied");
   IntPtr mem=IntPtr.Zero;
   try{
     mem=VirtualAllocEx(proc,IntPtr.Zero,(UIntPtr)4096,0x3000,4);if(mem==IntPtr.Zero)throw new Exception("tree buffer allocation failed");
     var rows=new List<TreeEntry>();Visit(tree,Msg(tree,0x110a,IntPtr.Zero,IntPtr.Zero),0,proc,mem,rows);return rows.ToArray();
   }finally{if(mem!=IntPtr.Zero)VirtualFreeEx(proc,mem,UIntPtr.Zero,0x8000);CloseHandle(proc);}
 }
 public static bool SetBlockSlider(IntPtr dialog,uint pid,int sliderId,int displayId,int desired){
   if(Pid(dialog)!=pid||ClassName(dialog)!="#32770"||Title(dialog)!="Create New Terrain"||desired<18||desired>52)return false;
   var rows=Children(dialog);
   var sliders=new List<Win>(rows).FindAll(w=>w.Id==sliderId&&w.Visible&&w.Enabled&&w.ClassName.Equals("msctls_trackbar32",StringComparison.OrdinalIgnoreCase));
   var labels=new List<Win>(rows).FindAll(w=>w.Id==displayId&&w.ClassName=="Static");
   if(sliders.Count!=1||labels.Count!=1)return false;
   IntPtr slider=new IntPtr(sliders[0].Hwnd),label=new IntPtr(labels[0].Hwnd);
   if(Pid(slider)!=pid||Pid(label)!=pid)return false;
   int min=Msg(slider,0x401,IntPtr.Zero,IntPtr.Zero).ToInt32(),max=Msg(slider,0x402,IntPtr.Zero,IntPtr.Zero).ToInt32();
   if(min<0||max>100||max<min)return false;
   for(int pos=min;pos<=max;pos++){
      Msg(slider,0x405,new IntPtr(1),new IntPtr(pos));
      Msg(dialog,0x0114,new IntPtr(4|(pos<<16)),slider);
      if(ControlText(label,pid).Trim()==desired.ToString())return true;
   }
   return false;
 }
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
 $panes=@($receipt.uia|Where-Object {$_.name -ceq 'File View' -and $_.id -ceq '133' -and -not $_.offscreen -and $_.enabled})
 if($panes.Count -ne 1){$receipt.status='blocked-file-view-not-unique';return}
 $pane=$panes[0]
 $trees=@($receipt.windows|Where-Object {$_.ClassName -ceq 'SysTreeView32' -and $_.Visible -and $_.Enabled -and $_.X -ge $pane.x -and ($_.X+$_.W) -le ($pane.x+$pane.width) -and $_.Y -ge $pane.y -and ($_.Y+$_.H) -le ($pane.y+$pane.height)})
 if($trees.Count -ne 1){$receipt.status='blocked-file-tree-not-unique';return}
 $receipt.tree_native=[FixtureUI]::TreeContext([IntPtr]$trees[0].Hwnd,$epid,'prebuild')
 if($receipt.tree_native.Status -cne 'context-request-posted'){$receipt.status=$receipt.tree_native.Status;return}
 $receipt.input_sent=$true
 Start-Sleep -Milliseconds 1000
 $receipt.menu_windows=@([FixtureUI]::Tops($epid))
 $receipt.menu_uia=@(UIList $h)
 $receipt.native_menu=@()
 foreach($w in $receipt.menu_windows){
   if($w.Hwnd -eq $h.ToInt64()){continue}
   $receipt.menu_uia+=@(UIList ([IntPtr]$w.Hwnd))
   $receipt.native_menu+=@([FixtureUI]::PopupItems([IntPtr]$w.Hwnd,$epid))
   if($w.W -gt 20 -and $w.H -gt 20){$null=Shot ([IntPtr]$w.Hwnd) ('popup-'+$w.Hwnd)}
 }
 $receipt.status='tree-context-requested'
 $receipt.menu_shot=Shot $h 'fixture-menu' $true
 $items=@($receipt.native_menu|Where-Object {($_.Name -replace '&','') -match '^New Terrain(?:\.\.\.)?$' -and -not $_.HasSubmenu -and ($_.State -band 3) -eq 0 -and $_.Id -ne 4294967295})
 if($Stage -in @('dialog','create') -and $items.Count -eq 1){
    $selection=$items[0]
    $receipt.menu_owner=[FixtureUI]::MenuOwner([IntPtr]$selection.Popup,$epid)
    if($receipt.menu_owner -ne 0){$receipt.menu_owner_class=[FixtureUI]::ClassName([IntPtr]$receipt.menu_owner);$receipt.menu_owner_title=[FixtureUI]::Title([IntPtr]$receipt.menu_owner)}
    $receipt.menu_click_posted=[FixtureUI]::InvokePopup($selection,$epid)
    Start-Sleep -Seconds 2
    $still=@([FixtureUI]::Tops($epid)|Where-Object {$_.Hwnd -eq $selection.Popup})
    if($still.Count -eq 1 -and $receipt.menu_owner -ne 0){
       $receipt.cancel_and_command_posted=[FixtureUI]::CancelAndInvoke([IntPtr]$selection.Popup,[IntPtr]$receipt.menu_owner,$epid,[uint32]$selection.Id)
    }
    # A posted popup click may dismiss the menu without selecting anything
    # when the real cursor is elsewhere. If there is no modal or new document,
    # deliver the exact discovered command to its original native menu owner.
    Start-Sleep -Seconds 2
    $tops=@([FixtureUI]::Tops($epid))
    $p.Refresh()
    if($tops.Count -eq 1 -and $tops[0].Hwnd -eq $h.ToInt64() -and $p.MainWindowTitle -match '^Untitled - SnowRunner' -and $receipt.menu_owner -ne 0 -and -not $receipt.cancel_and_command_posted){
       $receipt.owner_command_posted=[FixtureUI]::InvokeClosedMenuOwner([IntPtr]$receipt.menu_owner,$epid,[uint32]$selection.Id)
    }
    if($receipt.menu_click_posted -or $receipt.cancel_and_command_posted -or $receipt.owner_command_posted){
      Start-Sleep -Seconds 2
      $receipt.status='new-terrain-command-posted'
      $receipt.dialog_windows=@([FixtureUI]::Tops($epid))
      $receipt.dialog_uia=@()
      foreach($w in $receipt.dialog_windows){
        $receipt.dialog_uia+=@(UIList ([IntPtr]$w.Hwnd))
        if($w.Hwnd -ne $h.ToInt64()){$null=Shot ([IntPtr]$w.Hwnd) ('dialog-'+$w.Hwnd)}
      }
      $receipt.dialog_shot=Shot $h 'fixture-dialog' $true
      if(@($receipt.dialog_windows|Where-Object {$_.ClassName -ceq '#32770' -and $_.Enabled}).Count -gt 0){$receipt.status='native-dialog-observed'}
      if($Stage -eq 'create' -and $receipt.status -eq 'native-dialog-observed'){
        $dialogs=@($receipt.dialog_windows|Where-Object {$_.ClassName -ceq '#32770' -and $_.Enabled -and $_.Title -ceq 'Create New Terrain'})
        if($dialogs.Count -ne 1){$receipt.status='blocked-create-dialog-not-unique';return}
        $dlg=[IntPtr]$dialogs[0].Hwnd
        $controls=@([FixtureUI]::Children($dlg))
        $receipt.create_controls=$controls
        $sliders=@([FixtureUI]::DialogSliders($dlg,$epid))
        $receipt.native_sliders=$sliders
        $nameFields=@($controls|Where-Object {$_.ClassName -ceq 'Edit' -and $_.Enabled -and $_.Visible})
        $ok=@($controls|Where-Object {$_.ClassName -ceq 'Button' -and $_.Id -eq 1 -and $_.Visible -and $_.Enabled})
        $u=@($controls|Where-Object {$_.Id -eq 1076 -and $_.ClassName -ceq 'Static'})
        $v=@($controls|Where-Object {$_.Id -eq 1077 -and $_.ClassName -ceq 'Static'})
        $mh=@($controls|Where-Object {$_.Id -eq 1100 -and $_.ClassName -ceq 'Static'})
        if($nameFields.Count -ne 1 -or $ok.Count -ne 1 -or $u.Count -ne 1 -or $v.Count -ne 1 -or $mh.Count -ne 1){$receipt.status='blocked-create-control-layout';return}
        $receipt.requested_blocks=$Blocks
        $receipt.u_slider_set=[FixtureUI]::SetBlockSlider($dlg,$epid,1073,1076,$Blocks)
        $receipt.v_slider_set=[FixtureUI]::SetBlockSlider($dlg,$epid,1074,1077,$Blocks)
        $blocksU=[FixtureUI]::ControlText([IntPtr]$u[0].Hwnd,$epid)
        $blocksV=[FixtureUI]::ControlText([IntPtr]$v[0].Hwnd,$epid)
        $height=[FixtureUI]::ControlText([IntPtr]$mh[0].Hwnd,$epid)
        $receipt.creation_dimensions=@{u=$blocksU;v=$blocksV;max_height=$height}
        $receipt.dimension_dialog=Shot $dlg 'dimension-qualified'
        if(-not $receipt.u_slider_set -or -not $receipt.v_slider_set -or $blocksU -cne [string]$Blocks -or $blocksV -cne [string]$Blocks -or $height -cne '64'){$receipt.status='blocked-unexpected-calibration-dimensions';return}
        $run=[string]$env:GITHUB_RUN_ID
        if($run -notmatch '^[0-9]{5,15}$'){throw 'Invalid run identity'}
        $fixture='level_plamer_e03_blank_'+$run
        $receipt.fixture_name=$fixture
        $roots=@()
        $doc=[Environment]::GetFolderPath('MyDocuments')
        $gameData=Join-Path $doc 'My Games\SnowRunner'
        foreach($r in @((Join-Path $gameData 'Media\prebuild'),(Join-Path $gameData 'base\Media\prebuild'),(Join-Path $gameData 'base\prebuild'))){if(Test-Path -LiteralPath $r -PathType Container){$roots+=,$r}}
        $receipt.candidate_source_roots=$roots
        foreach($r in $roots){
          if((Test-Path -LiteralPath (Join-Path $r $fixture)) -or (Test-Path -LiteralPath (Join-Path $r ($fixture+'.xml')))){throw 'Fixture name already exists'}
        }
        $edit=[IntPtr]$nameFields[0].Hwnd
        if([FixtureUI]::ControlText($edit,$epid) -ne ''){$receipt.status='blocked-nonempty-name';return}
        if(-not [FixtureUI]::SetControlText($edit,$epid,$fixture)){$receipt.status='blocked-name-write';return}
        $receipt.named_dialog=Shot $dlg 'fixture-named'
        if(-not [FixtureUI]::ConfirmTerrain($dlg,[IntPtr]$ok[0].Hwnd,$epid)){$receipt.status='blocked-create-confirmation';return}
        $receipt.status='terrain-create-command-posted'
        $receipt.creation_command_sent=$true
        for($wait=0;$wait -lt 50;$wait++){
           Start-Sleep -Seconds 1
           $p.Refresh()
           if($p.HasExited){$receipt.status='editor-exited-during-create';break}
           $current=@([FixtureUI]::Tops($epid))
           if($p.MainWindowTitle -match [regex]::Escape($fixture)){break}
           if(@($current|Where-Object {$_.ClassName -ceq '#32770' -and $_.Title -cne 'Create New Terrain'}).Count -gt 0){break}
        }
        # The initial native creation writes source scaffolding before asking
        # whether to create its missing scene. Only confirm the exact observed
        # prompt for this freshly named, isolated calibration map.
        $p.Refresh()
        $scenePrompts=@([FixtureUI]::Tops($epid)|Where-Object {$_.ClassName -ceq '#32770' -and $_.Title -ceq 'SnowRunner Editor' -and $_.Enabled})
        if($scenePrompts.Count -eq 1){
          $sceneDlg=[IntPtr]$scenePrompts[0].Hwnd
          $receipt.scene_prompt_shot=Shot $sceneDlg 'fixture-create-scene-prompt'
          $receipt.scene_prompt_controls=@([FixtureUI]::Children($sceneDlg))
          $receipt.scene_creation_confirmed=[FixtureUI]::ConfirmNewScene($sceneDlg,$epid)
          if($receipt.scene_creation_confirmed){
            $receipt.status='native-scene-create-confirmed'
            $receipt.mask_warnings=@()
            $receipt.unknown_modal=$null
            $deadline=[DateTime]::UtcNow.AddSeconds(240)
            while([DateTime]::UtcNow -lt $deadline){
              Start-Sleep -Milliseconds 350
              $p.Refresh()
              if($p.HasExited){break}
              $current=@([FixtureUI]::Tops($epid))
              $active=@($current|Where-Object {$_.ClassName -ceq '#32770' -and $_.Enabled -and -not ($_.Title -ceq 'Snapping' -and [FixtureUI]::IsWindowEnabled($h))})
              if($p.MainWindowTitle -match [regex]::Escape($fixture) -and $active.Count -eq 0){break}
              if($active.Count -eq 0){continue}
              $unexpected=@()
              foreach($modal in $active){
                if($modal.Title -ceq 'Building Terrain'){continue}
                $win=[IntPtr]$modal.Hwnd
                $msg=[FixtureUI]::FixtureMaskWarning($win,$epid,$fixture)
                if($msg -and $receipt.mask_warnings.Count -lt 32){
                  $entry=@{message=$msg;acknowledged=$false;index=$receipt.mask_warnings.Count}
                  if($receipt.mask_warnings.Count -eq 0){$entry.screenshot=Shot $win 'first-fixture-mask-warning'}
                  $entry.acknowledged=$false
                  $receipt.mask_warnings+=,$entry
                  Write-Host ('PLAMER_FIXTURE_MASK_WARNING '+($entry|ConvertTo-Json -Compress -Depth 6))
                  if(-not $entry.acknowledged){$unexpected+=,$modal}
                }else{
                  $unexpected+=,$modal
                }
              }
              if($unexpected.Count){
                $receipt.unknown_modal=@($unexpected)
                $receipt.status='blocked-unrecognized-or-excessive-build-warning'
                break
              }
            }
          }
        }
        $p.Refresh()
        $receipt.created_title=$p.MainWindowTitle
        $receipt.created_windows=@([FixtureUI]::Tops($epid))
        $receipt.created_shot=Shot $h 'fixture-created' $true
        if(-not $receipt.created_shot){$receipt.created_shot=Shot $h 'fixture-created'}
        foreach($w in $receipt.created_windows){if($w.Hwnd -ne $h.ToInt64()){$null=Shot ([IntPtr]$w.Hwnd) ('post-create-'+$w.Hwnd)}}
        $receipt.created_sources=@()
        # Search only the exact new fixture name under scoped editor source roots.
        foreach($r in @((Join-Path $gameData 'Media\prebuild'),(Join-Path $gameData 'base\Media\prebuild'),(Join-Path $gameData 'base\prebuild'))){
          if(-not(Test-Path -LiteralPath $r -PathType Container)){continue}
          foreach($item in @((Join-Path $r $fixture),(Join-Path $r ($fixture+'.xml')))){
            if(Test-Path -LiteralPath $item -PathType Leaf){
              $f=Get-Item -LiteralPath $item
              $receipt.created_sources+=@{root=$r;relative=$f.Name;bytes=$f.Length;sha256=(Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash}
            }elseif(Test-Path -LiteralPath $item -PathType Container){
              foreach($f in @(Get-ChildItem -LiteralPath $item -File -Recurse -ErrorAction Stop|Select-Object -First 500)){
                if($f.Attributes -band [IO.FileAttributes]::ReparsePoint){continue}
                $receipt.created_sources+=@{root=$r;relative=$f.FullName.Substring($r.Length+1);bytes=$f.Length;sha256=(Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash}
              }
            }
          }
        }
        $receipt.scene_tree=@()
        if($receipt.created_title -match [regex]::Escape($fixture)){
          $now=@([FixtureUI]::Children($h))
          $scenePane=@($now|Where-Object {$_.Title -ceq 'Scene View' -and $_.Visible -and $_.Enabled})
          if($scenePane.Count -eq 1){
            $sp=$scenePane[0]
            $st=@($now|Where-Object {$_.ClassName -ceq 'SysTreeView32' -and $_.Visible -and $_.X -ge $sp.X -and ($_.X+$_.W) -le ($sp.X+$sp.W) -and $_.Y -ge $sp.Y -and ($_.Y+$_.H) -le ($sp.Y+$sp.H)})
            if($st.Count -eq 1){$receipt.scene_tree=@([FixtureUI]::InspectTree([IntPtr]$st[0].Hwnd,$epid))}
          }
          $receipt.fixture_created=$true
          $names=@($receipt.scene_tree|ForEach-Object {$_.Name})
          $receipt.scene_tree_verified=($names -ccontains '(Terrain)') -and ($names -ccontains '(Geometry)') -and ($names -ccontains 'Zones') -and ($names -ccontains 'PbrMaterials')
          $receipt.status='native-fixture-created'
          if($receipt.created_sources.Count -gt 0 -and $receipt.scene_tree_verified){$receipt.status='native-fixture-source-written'}
          if(@($receipt.mask_warnings).Count -gt 0){$receipt.status='native-fixture-opened-with-material-warnings'}
        }
      }

    }
 }else{
   $receipt.menu_label_matches=@($receipt.menu_uia|Where-Object {$_.name -match '^New Terrain(?:\.\.\.)?$' -and $_.enabled -and -not $_.offscreen})
 }
}finally{
 $receipt|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $ReportDir 'fixture-probe.json') -Encoding UTF8
 Write-Host ('PLAMER_E03A_BLANK '+($receipt|ConvertTo-Json -Depth 12 -Compress))
 Write-Host ('PLAMER_E03A_BLANK_HASH '+(Get-FileHash -LiteralPath (Join-Path $ReportDir 'fixture-probe.json') -Algorithm SHA256).Hash)
}
