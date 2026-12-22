# 把 Unity 编辑器主窗口切到前台（录屏前用：Unity 失焦时编辑器节流，逐帧录屏会掉到 0~5 帧/秒）
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W { [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c);
 [DllImport("user32.dll")] public static extern void keybd_event(byte k,byte s,int f,int e); }
"@
$p = Get-Process Unity -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $p) { "no unity window"; exit 1 }
[W]::keybd_event(0x12,0,0,0); [W]::keybd_event(0x12,0,2,0)   # 先按一下 Alt，绕过前台锁
[W]::ShowWindow($p.MainWindowHandle, 5) | Out-Null
"focus=" + [W]::SetForegroundWindow($p.MainWindowHandle) + " title=" + $p.MainWindowTitle
