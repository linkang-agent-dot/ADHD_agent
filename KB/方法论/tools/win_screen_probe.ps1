# Windows screen / click diagnosis probe (DPI-aware, physical pixels).
# Usage:
#   pwsh -File win_screen_probe.ps1 list            # screens + all visible windows >300px (z-order, cloaked, exstyle)
#   pwsh -File win_screen_probe.ps1 hit 500,500 1800,1000   # which window gets clicks at these points
#   pwsh -File win_screen_probe.ps1 consoles        # background processes' console windows (vis=False ones can show as white blocks)
#   pwsh -File win_screen_probe.ps1 clicks 25      # low-level mouse hook: log real clicks for N seconds (ask user to click)
# Pitfall avoided: EnumWindows callbacks are written in C# and collected into a List;
# a PowerShell scriptblock callback silently swallows output and makes you think "no windows".
param([string]$Mode = 'list', [Parameter(ValueFromRemainingArguments = $true)][string[]]$Rest)

$src = @'
using System;using System.Text;using System.Runtime.InteropServices;using System.Collections.Generic;using System.Diagnostics;
public class Probe{
 [DllImport("user32.dll")]public static extern bool SetProcessDpiAwarenessContext(IntPtr v);
 public delegate bool EP(IntPtr h,IntPtr l);
 [DllImport("user32.dll")]static extern bool EnumWindows(EP f,IntPtr l);
 [DllImport("user32.dll")]static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll")]static extern bool IsHungAppWindow(IntPtr h);
 [DllImport("user32.dll")]static extern int GetWindowLong(IntPtr h,int i);
 [DllImport("user32.dll")]static extern bool GetWindowRect(IntPtr h,out R r);
 [DllImport("user32.dll")]static extern int GetWindowText(IntPtr h,StringBuilder s,int n);
 [DllImport("user32.dll")]static extern int GetClassName(IntPtr h,StringBuilder s,int n);
 [DllImport("user32.dll")]static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);
 [DllImport("user32.dll")]static extern IntPtr WindowFromPoint(P p);
 [DllImport("user32.dll")]static extern IntPtr GetAncestor(IntPtr h,uint f);
 [DllImport("dwmapi.dll")]static extern int DwmGetWindowAttribute(IntPtr h,int a,out int v,int s);
 [DllImport("user32.dll")]static extern IntPtr SetWindowsHookEx(int id,LP f,IntPtr m,uint t);
 [DllImport("user32.dll")]static extern IntPtr CallNextHookEx(IntPtr h,int n,IntPtr w,IntPtr l);
 [DllImport("user32.dll")]static extern bool UnhookWindowsHookEx(IntPtr h);
 [DllImport("user32.dll")]static extern bool PeekMessage(out MSG m,IntPtr h,uint a,uint b,uint r);
 [DllImport("kernel32.dll")]static extern IntPtr GetModuleHandle(string n);
 public delegate IntPtr LP(int n,IntPtr w,IntPtr l);
 [StructLayout(LayoutKind.Sequential)]public struct R{public int L,T,Rr,B;}
 [StructLayout(LayoutKind.Sequential)]public struct P{public int X,Y;}
 [StructLayout(LayoutKind.Sequential)]struct MS{public P pt;public uint d,flags,time;public IntPtr ex;}
 [StructLayout(LayoutKind.Sequential)]struct MSG{public IntPtr h;public uint m;public IntPtr w,l;public uint t;public P p;}
 public static string Desc(IntPtr h){R r;GetWindowRect(h,out r);var t=new StringBuilder(200);GetWindowText(h,t,200);var c=new StringBuilder(200);GetClassName(h,c,200);uint p;GetWindowThreadProcessId(h,out p);int cl;DwmGetWindowAttribute(h,14,out cl,4);
  string pn="?";try{pn=Process.GetProcessById((int)p).ProcessName;}catch{}
  return string.Format("{0}[{1}] '{2}' {3} ({4},{5})-({6},{7}) ex=0x{8:X} cloaked={9} hung={10}",pn,p,t,c,r.L,r.T,r.Rr,r.B,GetWindowLong(h,-20),cl,IsHungAppWindow(h));}
 public static List<string> List(){var o=new List<string>();int z=0;EnumWindows((h,l)=>{z++;R r;GetWindowRect(h,out r);
  if(IsWindowVisible(h)&&(r.Rr-r.L)>300&&(r.B-r.T)>300)o.Add("z"+z+" "+Desc(h));return true;},IntPtr.Zero);return o;}
 public static List<string> Consoles(){var o=new List<string>();EnumWindows((h,l)=>{var c=new StringBuilder(200);GetClassName(h,c,200);
  if(c.ToString()=="ConsoleWindowClass"){uint p;GetWindowThreadProcessId(h,out p);o.Add("vis="+IsWindowVisible(h)+" "+Desc(h));}return true;},IntPtr.Zero);return o;}
 public static string Hit(int x,int y){var p=new P{X=x,Y=y};return "("+x+","+y+") -> "+Desc(GetAncestor(WindowFromPoint(p),2));}
 static LP keep;static IntPtr hk;
 public static void Clicks(int sec){keep=Cb;hk=SetWindowsHookEx(14,keep,GetModuleHandle(null),0);var sw=Stopwatch.StartNew();MSG m;
  while(sw.Elapsed.TotalSeconds<sec){PeekMessage(out m,IntPtr.Zero,0,0,1);System.Threading.Thread.Sleep(5);}UnhookWindowsHookEx(hk);}
 static IntPtr Cb(int n,IntPtr w,IntPtr l){int msg=w.ToInt32();
  if(n>=0&&(msg==0x201||msg==0x202||msg==0x204)){var s=(MS)Marshal.PtrToStructure(l,typeof(MS));
   Console.WriteLine(DateTime.Now.ToString("HH:mm:ss.fff")+" "+(msg==0x201?"Ldown":msg==0x202?"Lup  ":"Rdown")+" injected="+((s.flags&1)!=0)+" "+Hit(s.pt.X,s.pt.Y));}
  return CallNextHookEx(hk,n,w,l);}
}
'@
Add-Type $src
[Probe]::SetProcessDpiAwarenessContext([IntPtr]-4) | Out-Null   # physical pixels, otherwise coords are DPI-scaled
Add-Type -AssemblyName System.Windows.Forms
switch ($Mode) {
  'list'   { [System.Windows.Forms.Screen]::AllScreens | % { '{0} primary={1} {2}' -f $_.DeviceName, $_.Primary, $_.Bounds }; [Probe]::List() }
  'hit'    { foreach ($a in $Rest) { $xy = $a -split ','; [Probe]::Hit([int]$xy[0], [int]$xy[1]) } }
  'consoles' { [Probe]::Consoles() }   # hidden console windows: a white block whose rect matches one = leaked console surface
  'clicks' { $s = if ($Rest) { [int]$Rest[0] } else { 20 }; "listening $s s..."; [Probe]::Clicks($s); 'done' }
  default  { 'modes: list | hit x,y ... | clicks N' }
}
