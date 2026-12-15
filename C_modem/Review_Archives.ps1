param(
    [string]$BaseUrl = 'http://127.0.0.1:8767',
    [string]$OutputDirectory = ''
)
$ErrorActionPreference = 'Stop'
$packageRoot = Split-Path -Parent $PSScriptRoot
if (-not $OutputDirectory) { $OutputDirectory = Join-Path $packageRoot 'REVIEW_OUTPUT' }
$null = New-Item -ItemType Directory -Force -Path $OutputDirectory
$status = Invoke-RestMethod -Uri "$BaseUrl/api/status"
if ($status.app -ne 'RoomSignal' -or $status.version -ne '5.0.0') { throw 'Start the included Room Signal v5 application first.' }

function Read-Pcm16Mono([string]$Path) {
    $fileBytes = [IO.File]::ReadAllBytes($Path)
    if ([Text.Encoding]::ASCII.GetString($fileBytes,0,4) -ne 'RIFF' -or [Text.Encoding]::ASCII.GetString($fileBytes,8,4) -ne 'WAVE') { throw "Not a WAV: $Path" }
    $offset = 12; $pcmOffset = -1; $pcmSize = 0; $format = 0; $channels = 0; $rate = 0; $bits = 0
    while ($offset + 8 -le $fileBytes.Length) {
        $kind = [Text.Encoding]::ASCII.GetString($fileBytes,$offset,4)
        $size = [BitConverter]::ToUInt32($fileBytes,$offset+4)
        $start = $offset + 8
        if ($start + $size -gt $fileBytes.Length) { throw 'Truncated WAV chunk' }
        if ($kind -eq 'fmt ') {
            $format = [BitConverter]::ToUInt16($fileBytes,$start)
            $channels = [BitConverter]::ToUInt16($fileBytes,$start+2)
            $rate = [BitConverter]::ToUInt32($fileBytes,$start+4)
            $bits = [BitConverter]::ToUInt16($fileBytes,$start+14)
        }
        if ($kind -eq 'data') { $pcmOffset = $start; $pcmSize = $size }
        $offset = $start + $size + ($size % 2)
    }
    if ($format -ne 1 -or $channels -ne 1 -or $bits -ne 16 -or $rate -ne 48000 -or $pcmOffset -lt 0) { throw 'Expected mono PCM16 WAV at 48000 Hz.' }
    $sampleCount = [int]($pcmSize / 2)
    $floatSamples = New-Object 'single[]' $sampleCount
    for ($i = 0; $i -lt $sampleCount; $i++) { $floatSamples[$i] = [single]([BitConverter]::ToInt16($fileBytes,$pcmOffset+2*$i) / 32768.0) }
    $raw = New-Object 'byte[]' ($sampleCount*4)
    [Buffer]::BlockCopy($floatSamples,0,$raw,0,$raw.Length)
    return ,$raw
}

$cases = @(
    @{ name='C_03m'; path='data/raw/C/1204_C_d03_v2.wav'; mode='single'; expected=@('OUC'); crc=@($true) },
    @{ name='C_2m'; path='data/raw/C/1204_C_d20_v1.wav'; mode='single'; expected=@(''); crc=@($false) },
    @{ name='D1_trial1'; path='materials/D1/01_双路频分复用_v3/field/trial1.wav'; mode='dual'; expected=@('OUC',''); crc=@($true,$false) },
    @{ name='D1_trial2'; path='materials/D1/01_双路频分复用_v3/field/trial2.wav'; mode='dual'; expected=@('OUC','HELLO'); crc=@($true,$true) }
)
$summary = @()
foreach ($case in $cases) {
    $path = Join-Path $packageRoot $case.path
    $raw = Read-Pcm16Mono $path
    $metadata = @{ source='archived_WAV_recheck'; archive_file=$case.path; microphone_used=$false } | ConvertTo-Json -Compress
    $headers = @{ 'X-Demo-Token'=$status.token; 'X-Sample-Rate'='48000'; 'X-Receiver-Mode'=$case.mode; 'X-Capture-Metadata'=[Uri]::EscapeDataString($metadata) }
    $result = Invoke-RestMethod -Uri "$BaseUrl/api/decode" -Method Post -Headers $headers -ContentType 'application/octet-stream' -Body $raw -TimeoutSec 120
    $matches = $result.channels.Count -eq $case.expected.Count
    for ($j=0; $j -lt $result.channels.Count; $j++) {
        if ($result.channels[$j].text -cne $case.expected[$j] -or $result.channels[$j].ok -ne $case.crc[$j]) { $matches = $false }
    }
    $result | Add-Member -NotePropertyName archived_source -NotePropertyValue $case.path
    $result | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $OutputDirectory ($case.name+'.json')) -Encoding UTF8
    $row = [pscustomobject]@{case=$case.name; archive=$case.path; decoded=($result.channels.text -join ' / '); CRC=($result.channels.ok -join ' / '); matches_archive=$matches}
    $summary += $row
    $row | Format-List | Out-Host
}
$summary | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $OutputDirectory 'review_summary.json') -Encoding UTF8
if (@($summary | Where-Object { -not $_.matches_archive }).Count -gt 0) { throw 'A recheck differs from the archive. Keep the output for review.' }
Write-Host "All four archive rechecks matched. Results: $OutputDirectory"
