$log = "G:\UE5\FireRescue\Saved\web_after.log"
Start-Transcript -Path $log -Force | Out-Null
Write-Output ("START " + (Get-Date -Format o))
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
Start-Sleep -Seconds 8

function Get-LauncherChildren {
    $p = Get-Process EpicGamesLauncher -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $p) { return @() }
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    $cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ProcessIdProperty, $p.Id)
    return $root.FindAll([System.Windows.Automation.TreeScope]::Children, $cond)
}

function Invoke-ByName($name) {
    $wins = Get-LauncherChildren
    foreach ($w in $wins) {
        $els = $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
        foreach ($e in $els) {
            if ($e.Current.Name -eq $name) {
                try {
                    $ip = $e.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
                    $ip.Invoke()
                    Write-Output ("INVOKED " + $name)
                    return $true
                } catch { Write-Output ("invoke failed " + $name + " : " + $_.Exception.Message) }
            }
        }
    }
    Write-Output ("NOT FOUND " + $name)
    return $false
}

Invoke-ByName "Modify"
Start-Sleep -Seconds 3

# log current visible short texts
$wins = Get-LauncherChildren
foreach ($w in $wins) {
    $els = $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    foreach ($e in $els) {
        $c = $e.Current
        if ($c.IsOffscreen -or -not $c.Name) { continue }
        if ($c.Name.Length -lt 90 -and $c.ControlType.ProgrammaticName -match 'Text|Button') {
            if ($c.Name -match 'GB|MB|%|download|Download|queue|Queue|disk|Disk|Modify|Retry|Close|Error|couldn|Couldn|platform|Wasm|Apply') {
                Write-Output ("TXT: " + $c.Name)
            }
        }
    }
}

Start-Sleep -Seconds 25
Write-Output "--- after 30s ---"
$wins = Get-LauncherChildren
foreach ($w in $wins) {
    $els = $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    foreach ($e in $els) {
        $c = $e.Current
        if ($c.IsOffscreen -or -not $c.Name) { continue }
        if ($c.Name.Length -lt 90 -and $c.ControlType.ProgrammaticName -match 'Text|Button') {
            if ($c.Name -match 'GB|MB|%|download|Download|queue|Queue|disk|Disk|Modify|Retry|Close|Error|couldn|Couldn|platform|Wasm|Apply') {
                Write-Output ("TXT2: " + $c.Name)
            }
        }
    }
}

Write-Output ("RELAUNCH EDITOR " + (Get-Date -Format o))
Start-Process "G:\UE5\FireRescue\FireRescue.uproject"
Start-Sleep -Seconds 10
Write-Output "DONE"
Stop-Transcript | Out-Null
