$log = "G:\UE5\FireRescue\Saved\web_install3.log"
Start-Transcript -Path $log -Force | Out-Null
Write-Output ("START " + (Get-Date -Format o))

Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class Wl3 {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowTextLength(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, System.Text.StringBuilder s, int n);
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  public static IntPtr Find(string name) {
    IntPtr res = IntPtr.Zero;
    EnumWindows((h, l) => { int n = GetWindowTextLength(h); if (n == 0) return true; var t = new System.Text.StringBuilder(n + 1); GetWindowText(h, t, n + 1); if (t.ToString() == name) { res = h; return false; } return true; }, IntPtr.Zero);
    return res;
  }
  public static string Focus(string name) {
    var h = Find(name); if (h == IntPtr.Zero) return "nohwnd";
    ShowWindow(h, 9);
    keybd_event(0x12, 0, 0, UIntPtr.Zero);
    keybd_event(0x12, 0, 2, UIntPtr.Zero);
    SetForegroundWindow(h);
    System.Threading.Thread.Sleep(300);
    return "fg=" + (GetForegroundWindow() == h) + " hwnd=" + h;
  }
  public static void Click(int x, int y) { SetCursorPos(x, y); System.Threading.Thread.Sleep(250); mouse_event(2, 0, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(70); mouse_event(4, 0, 0, 0, UIntPtr.Zero); }
}
"@
[Wl3]::SetProcessDPIAware() | Out-Null

function Get-Wins {
    $p = Get-Process EpicGamesLauncher -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $p) { return @() }
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    $cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ProcessIdProperty, $p.Id)
    return $root.FindAll([System.Windows.Automation.TreeScope]::Children, $cond)
}
function Find-El($name) {
    foreach ($w in (Get-Wins)) {
        $els = $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
        foreach ($e in $els) { if ($e.Current.Name -eq $name) { return $e } }
    }
    return $null
}
function Wait-El($name, $tries, $ms) {
    for ($i = 0; $i -lt $tries; $i++) {
        $e = Find-El $name
        if ($e) { return $e }
        Start-Sleep -Milliseconds $ms
    }
    return $null
}
function Click-El($e) {
    $r = $e.Current.BoundingRectangle
    [Wl3]::Click([int]($r.X + $r.Width / 2), [int]($r.Y + $r.Height / 2))
}
function Shot($tag) {
    Add-Type -AssemblyName System.Windows.Forms, System.Drawing
    $vs = [System.Windows.Forms.SystemInformation]::VirtualScreen
    $bmp = New-Object System.Drawing.Bitmap $vs.Width, $vs.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($vs.Left, $vs.Top, 0, 0, $bmp.Size)
    $bmp.Save("G:\UE5\FireRescue\Saved\webstepp_" + $tag + ".png", [System.Drawing.Imaging.ImageFormat]::Png)
}
function Dump-Texts($tag) {
    foreach ($w in (Get-Wins)) {
        $els = $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
        foreach ($e in $els) {
            $c = $e.Current
            if ($c.IsOffscreen -or -not $c.Name) { continue }
            if ($c.Name.Length -lt 100 -and $c.ControlType.ProgrammaticName -match 'Text|Button') {
                if ($c.Name -match 'GB|MB|%|ownload|ueue|isk|Modify|etry|ouldn|rror|Wasm|Apply|omplet|ause|ancel|rogress|estor') { Write-Output ($tag + ": " + $c.Name) }
            }
        }
    }
}

Start-Sleep -Seconds 10
Write-Output ("focus: " + [Wl3]::Focus("Epic Games Launcher"))
Start-Sleep -Milliseconds 900

if (-not (Find-El "Modify")) {
    $mo = Wait-El "More options for Unreal Engine 5.9.0" 10 500
    if ($mo) { Click-El $mo; Write-Output "clicked more-options"; Start-Sleep -Milliseconds 1200 } else { Write-Output "no more-options" }
    $mm = Wait-El "Manage modules and plugins" 12 500
    if ($mm) { Click-El $mm; Write-Output "clicked manage modules" } else { Write-Output "no Manage modules menu item" }
    Shot "after_click"
}

$mod = Wait-El "Modify" 40 500
Write-Output ("modify present: " + ($mod -ne $null))
Shot "dialog"
$wasm = Wait-El "platform_Wasm" 30 500
if ($wasm) {
    Write-Output "wasm element found"
    try {
        $si = $wasm.GetCurrentPattern([System.Windows.Automation.ScrollItemPattern]::Pattern); $si.ScrollIntoView(); Start-Sleep -Milliseconds 700
        $tp = $wasm.GetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern)
        $st = $tp.Current.ToggleState.ToString(); Write-Output ("wasm before: " + $st)
        if ($st -ne "On") { $tp.Toggle(); Start-Sleep -Milliseconds 800; Write-Output ("wasm after: " + $tp.Current.ToggleState.ToString()) }
    } catch { Write-Output ("wasm err: " + $_.Exception.Message) }
} else { Write-Output "wasm element NOT found" }

Start-Sleep -Milliseconds 600
$mod = Find-El "Modify"
if ($mod) {
    try { $ip = $mod.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern); $ip.Invoke(); Write-Output "INVOKED Modify" } catch { Write-Output ("invoke err " + $_.Exception.Message); Click-El $mod; Write-Output "clicked Modify by mouse" }
} else { Write-Output "no Modify at click time" }

Start-Sleep -Seconds 4
Dump-Texts "T4"
Shot "after_modify"
Start-Sleep -Seconds 25
Dump-Texts "T29"
Shot "t29"
Start-Sleep -Seconds 45
Dump-Texts "T74"
Shot "t74"

Write-Output ("RELAUNCH EDITOR " + (Get-Date -Format o))
Start-Process "G:\UE5\FireRescue\FireRescue.uproject"
Write-Output "DONE"
Stop-Transcript | Out-Null
