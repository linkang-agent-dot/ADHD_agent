param($p)
Add-Type @"
using System;using System.Runtime.InteropServices;using Microsoft.Win32.SafeHandles;
public static class Z{[StructLayout(LayoutKind.Sequential)]public struct R{public long a;public long b;}
[DllImport("kernel32.dll",SetLastError=true)]public static extern bool DeviceIoControl(SafeFileHandle h,uint c,ref R i,int il,IntPtr o,int ol,out int r,IntPtr ov);}
"@
$fs=[System.IO.File]::Open($p,'Open','ReadWrite','ReadWrite,Delete')
$len=$fs.Length; $keep=1MB
$r=New-Object Z+R; $r.a=0; $r.b=[Math]::Max(0,$len-$keep); $n=0
$ok=[Z]::DeviceIoControl($fs.SafeFileHandle,0x980C8,[ref]$r,16,[IntPtr]::Zero,0,[ref]$n,[IntPtr]::Zero)
$fs.Close(); "ok=$ok len=$len"
