$log = "G:\UE5\FireRescue\Saved\web_install.log"
Start-Transcript -Path $log -Force | Out-Null
Write-Output ("START " + (Get-Date -Format o))

Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class Wl {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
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
  public static void Focus(string name) { var h = Find(name); if (h != IntPtr.Zero) { ShowWindow(h, 9); SetForegroundWindow(h); } }
  public static void Click(int x, int y) { SetCursorPos(x, y); System.Threading.Thread.Sleep(250); mouse_event(2, 0, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(70); mouse_event(4, 0, 0, 0, UIntPtr.Zero); }
}
"@
[Wl]::SetProcessDPIAware() | Out-Null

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
function Click-El($e) {
    $r = $e.Current.BoundingRectangle
    [Wl]::Click([int]($r.X + $r.Width / 2), [int]($r.Y + $r.Height / 2))
}

Start-Sleep -Seconds 8
[Wl]::Focus("Epic Games Launcher")
Start-Sleep -Milliseconds 800

# 1. open the dialog if it is not open
$mod = Find-El "Modify"
if (-not $mod) {
    $mo = Find-El "More options for Unreal Engine 5.9.0"
    if ($mo) {
        Click-El $mo
        Write-Output "clicked more-options"
        Start-Sleep -Milliseconds 1300
        $mm = Find-El "Manage modules and plugins"
        if ($mm) { Click-El $mm; Write-Output "clicked manage modules" } else { Write-Output "no Manage modules item" }
        Start-Sleep -Milliseconds 2500
    } else { Write-Output "no more-options button (launcher not on Tools page?)" }
}

# 2. toggle platform_Wasm
$wasm = Find-El "platform_Wasm"
if ($wasm) {
    try {
        $tp = $wasm.GetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern)
        $st = $tp.Current.ToggleState.ToString()
        Write-Output ("wasm state before: " + $st)
        if ($st -ne "On") { $tp.Toggle(); Start-Sleep -Milliseconds 600; Write-Output ("wasm state after: " + $tp.Current.ToggleState.ToString()) }
    } catch { Write-Output ("toggle err: " + $_.Exception.Message) }
} else { Write-Output "platform_Wasm element not found" }

Start-Sleep -Milliseconds 500

# 3. Modify
$mod = Find-El "Modify"
if ($mod) {
    try { $ip = $mod.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern); $ip.Invoke(); Write-Output "INVOKED Modify" } catch { Write-Output ("modify invoke err: " + $_.Exception.Message); Click-El $mod }
} else { Write-Output "no Modify button" }

Start-Sleep -Seconds 3

function Dump-Texts($tag) {
    foreach ($w in (Get-Wins)) {
        $els = $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
        foreach ($e in $els) {
            $c = $e.Current
            if ($c.IsOffscreen -or -not $c.Name) { continue }
            if ($c.Name.Length -lt 100 -and $c.ControlType.ProgrammaticName -match 'Text|Button') {
                if ($c.Name -match 'GB|MB|%|ownload|ueue|isk|Modify|etry|ouldn|rror|Wasm|Apply|omplet|ause|ancel|Progres') { Write-Output ($tag + ": " + $c.Name) }
            }
        }
    }
}
Dump-Texts "T3"
Start-Sleep -Seconds 30
Dump-Texts "T33"
Start-Sleep -Seconds 60
Dump-Texts "T93"

Write-Output ("RELAUNCH EDITOR " + (Get-Date -Format o))
Start-Process "G:\UE5\FireRescue\FireRescue.uproject"
Write-Output "DONE"
Stop-Transcript | Out-Null
