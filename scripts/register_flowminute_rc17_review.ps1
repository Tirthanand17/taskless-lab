# Reproducible on-demand review-only Task Scheduler registration.
# No daily trigger, no elevated privileges, no publisher invocation.
param(
    [Parameter(Mandatory=$true)][string]$Config,
    [Parameter(Mandatory=$true)][string]$Python,
    [switch]$Start
)
$ErrorActionPreference = 'Stop'
$name = 'FlowMinuteRC17ReviewTest'
$root = Split-Path -Parent $PSScriptRoot
$dir = Join-Path $root 'motion-v2\b1v10'
$launcher = Join-Path $dir 'scheduled_review_rc17.py'
foreach($f in @($Config,$Python,$launcher)){if(-not (Test-Path -LiteralPath $f -PathType Leaf)){throw 'Missing file'}}
$cfg = Get-Content -LiteralPath $Config -Raw | ConvertFrom-Json
if($cfg.review_only -ne $true){throw 'Review only required'}
if(Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue){throw 'Task exists; inspect it before changing it'}
$action=New-ScheduledTaskAction -Execute $Python -Argument ('"'+$launcher+'" --config "'+$Config+'"') -WorkingDirectory $dir
$settings=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 45) -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$principal=New-ScheduledTaskPrincipal -UserId (whoami) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $name -Action $action -Settings $settings -Principal $principal -Description 'FlowMinute RC17 review-only on-demand test; no publisher or recurring trigger'
if($Start){Start-ScheduledTask -TaskName $name}
