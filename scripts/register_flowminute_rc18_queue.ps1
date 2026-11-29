# Register a review-only queue checker. No publisher, no credentials, no elevation.
param(
    [Parameter(Mandatory=$true)][string]$Queue,
    [Parameter(Mandatory=$true)][string]$Assets,
    [Parameter(Mandatory=$true)][string]$FFmpeg,
    [Parameter(Mandatory=$true)][string]$Python
)
$ErrorActionPreference='Stop'
$name='FlowMinuteRC18DailyReviewQueue'
$root=Split-Path -Parent $PSScriptRoot
$dir=Join-Path $root 'motion-v2\b1v10'
$script=Join-Path $dir 'review_queue_rc18.py'
foreach($f in @($FFmpeg,$Python,$script)){if(-not (Test-Path -LiteralPath $f -PathType Leaf)){throw 'Missing required file'}}
foreach($f in @($Queue,$Assets)){if(-not (Test-Path -LiteralPath $f -PathType Container)){throw 'Missing required directory'}}
if((Get-TimeZone).Id -ne 'India Standard Time'){throw 'Verify timezone before registering'}
if(Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue){throw 'Existing task; no replacement'}
$arg='"'+$script+'" --queue "'+$Queue+'" --assets "'+$Assets+'" --ffmpeg "'+$FFmpeg+'"'
$action=New-ScheduledTaskAction -Execute $Python -Argument $arg -WorkingDirectory $dir
$trigger=New-ScheduledTaskTrigger -Daily -At '06:30'
$settings=New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 45) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$principal=New-ScheduledTaskPrincipal -UserId (whoami) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description 'Daily 06:30 IST queue check; reviewed selection only, no publishing, no topic repetition'
