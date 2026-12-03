# One-time portable native scene installation. No installed app, server, or network access.
$ErrorActionPreference='Stop'
$utf8=[Text.UTF8Encoding]::new($false)
function Read-Json([string]$p){Get-Content -LiteralPath $p -Raw -Encoding UTF8|ConvertFrom-Json}
function Write-Json([string]$p,$v){[IO.File]::WriteAllText($p,($v|ConvertTo-Json -Depth 100),$utf8)}
function Assert-Closed {if(@(Get-Process -ErrorAction SilentlyContinue|Where-Object {$_.ProcessName -match 'streamlabs|slobs'}).Count -gt 0){throw 'Close Streamlabs completely, including its tray process.'}}
function New-Id{[Guid]::NewGuid().ToString()}
try{
    Assert-Closed
    $slobs=Join-Path $env:APPDATA 'slobs-client';$dir=Join-Path $slobs 'SceneCollections';$manifestPath=Join-Path $dir 'manifest.json'
    if(!(Test-Path -LiteralPath $manifestPath -PathType Leaf)){throw 'Streamlabs manifest not found. Open Streamlabs once, close it, and retry.'}
    $manifest=Read-Json $manifestPath
    $active=@($manifest.collections|Where-Object {$_.id -eq $manifest.activeId -and !$_.deleted})
    if($active.Count -ne 1){throw 'Select a collection in Streamlabs first.'}
    $activePath=Join-Path $dir (([Guid]::Parse($active[0].id)).ToString()+'.json')
    $activeRoot=Read-Json $activePath
    if($activeRoot.schemaVersion -ne 5 -or $activeRoot.operatingSystem -ne 'win32'){throw 'Unsupported Streamlabs schema. Expected Windows schema 5.'}
    $name='MrCalzon02 - Solar (Public)'
    if(@($manifest.collections|Where-Object {$_.name -ceq $name -and !$_.deleted}).Count -gt 0){throw 'Public collection already installed. Rename it before adding another copy.'}
    $hash=(Get-FileHash -LiteralPath $manifestPath).Hash;$activeHash=(Get-FileHash -LiteralPath $activePath).Hash
    $root=Read-Json (Join-Path $PSScriptRoot 'Collection.template.json')
    if($root.scenes.items.Count -ne 12 -or $root.sources.items.Count -ne 40){throw 'Unexpected template size.'}
    $newId=New-Id;$assetDest=Join-Path (Join-Path $slobs 'Overlays') ('MrCalzon02-Solar-Public-'+$newId);$map=@{}
    foreach($s in $root.sources.items){
        if($s.type -eq 'monitor_capture'){throw 'Unexpected desktop capture.'}
        $old=$s.id;$s.id=$s.type+'_'+(New-Id);$map[$old]=$s.id
        foreach($p in @($s.settings.PSObject.Properties)){
            if($p.Value -is [string]){
                $v=[string]$p.Value
                if($v.StartsWith('@@ASSETS@@\')){$leaf=$v.Substring('@@ASSETS@@\'.Length);if([IO.Path]::GetFileName($leaf) -ne $leaf){throw 'Invalid asset name.'};$p.Value=Join-Path $assetDest $leaf}
                elseif($v.StartsWith('@@SLOBS@@\')){$p.Value=Join-Path $slobs ($v.Substring('@@SLOBS@@\'.Length))}
            }
        }
    }
    $count=0
    foreach($scene in $root.scenes.items){$scene.id='scene_'+(New-Id);foreach($i in $scene.sceneItems.items){if(!$map.ContainsKey($i.sourceId)){throw 'Missing source.'};$i.sourceId=$map[$i.sourceId];$i.id=New-Id;$count++}}
    if($count -ne 85 -or @($root.scenes.items|Where-Object {$_.active}).Count -ne 1){throw 'Invalid scene structure.'}
    $tr=New-Id;$root.transitions.transitions[0].id=$tr;$root.transitions.defaultTransitionId=$tr
    $timer=@($root.sources.items|Where-Object {$_.name -ceq 'Countdown | Interact to control'})
    $ti=@($root.scenes.items|ForEach-Object {$_.sceneItems.items}|Where-Object {$_.sourceId -eq $timer[0].id})
    if($timer.Count -ne 1 -or $timer[0].settings.width -ne 640 -or $timer[0].settings.height -ne 740 -or $timer[0].settings.shutdown -or $timer[0].settings.restart_when_active -or $ti.Count -ne 1 -or $ti[0].crop.bottom -ne 596){throw 'Timer configuration invalid.'}
    Write-Host '12 scenes; 40 reusable sources; no full desktop capture or private account data. Audio and capture require your explicit setup.'
    Write-Host 'Creates a new collection and backs up the current manifest. Existing collections will not be overwritten.'
    if((Read-Host 'Install? Type YES') -cne 'YES'){Write-Host 'Cancelled.';exit 0}
    Assert-Closed
    if((Get-FileHash -LiteralPath $manifestPath).Hash -ne $hash -or (Get-FileHash -LiteralPath $activePath).Hash -ne $activeHash){throw 'Configuration changed; retry.'}
    $backup=Join-Path (Join-Path $dir 'MrCalzon02-Backups') ('public-'+$newId);New-Item -ItemType Directory -Path $backup -Force|Out-Null
    Copy-Item -LiteralPath $manifestPath -Destination (Join-Path $backup 'manifest.json')
    Copy-Item -LiteralPath $activePath -Destination (Join-Path $backup ([IO.Path]::GetFileName($activePath)))
    New-Item -ItemType Directory -Path $assetDest -Force|Out-Null
    $prebuilt=Join-Path $PSScriptRoot 'Assets'
    if((Test-Path -LiteralPath $prebuilt -PathType Container) -and @(Get-ChildItem -LiteralPath $prebuilt -Filter '*.png' -File).Count -eq 15){Get-ChildItem -LiteralPath $prebuilt -Filter '*.png' -File|ForEach-Object {Copy-Item -LiteralPath $_.FullName -Destination $assetDest}}
    else{& (Join-Path $PSScriptRoot 'Build-Assets.ps1') -OutputDirectory $assetDest}
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'countdown.html') -Destination (Join-Path $assetDest 'countdown.html')
    foreach($s in $root.sources.items){foreach($p in @($s.settings.PSObject.Properties)){if($p.Value -is [string] -and ([string]$p.Value).StartsWith($assetDest+'\') -and !(Test-Path -LiteralPath $p.Value -PathType Leaf)){throw ('Missing asset for '+$s.name)}}}
    $target=Join-Path $dir ($newId+'.json');if(Test-Path -LiteralPath $target){throw 'Collection ID collision.'};Write-Json $target $root
    $check=Read-Json $target;if($check.scenes.items.Count -ne 12 -or $check.sources.items.Count -ne 40){throw 'Collection readback failed.'}
    $entry=[pscustomobject]@{id=$newId;name=$name;modified=[DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ss.fffZ');auto=$false;operatingSystem='win32';deleted=$false;needsRename=$false}
    $manifest.collections=@($entry)+@($manifest.collections);$tmp=Join-Path $dir ('manifest-'+$newId+'.tmp');Write-Json $tmp $manifest;$null=Read-Json $tmp
    Assert-Closed
    if((Get-FileHash -LiteralPath $manifestPath).Hash -ne $hash -or (Get-FileHash -LiteralPath $activePath).Hash -ne $activeHash){throw 'Configuration changed; manifest not replaced.'}
    [IO.File]::Replace($tmp,$manifestPath,(Join-Path $backup 'manifest-before-replace.json'))
    $after=Read-Json $manifestPath
    if(@($after.collections|Where-Object {$_.id -eq $newId}).Count -ne 1 -or (Get-FileHash -LiteralPath $activePath).Hash -ne $activeHash){throw 'Readback failed. Backup available.'}
    Write-Host 'Installed on disk. Select MrCalzon02 - Solar (Public) in Streamlabs.' -ForegroundColor Green
    Write-Host 'Starting Soon > Countdown | Interact to control > right-click > Interact. Do not open the HTML in an external browser.'
    exit 0
}catch{Write-Host ('Installation stopped: '+$_.Exception.Message) -ForegroundColor Red;exit 1}
