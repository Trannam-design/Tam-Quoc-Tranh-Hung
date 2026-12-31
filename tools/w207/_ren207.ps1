$ErrorActionPreference = "Stop"
$dir = "D:\07. Tam quốc tranh hùng\image\Nữ\Tập Thị"
$log = "D:\07. Tam quốc tranh hùng\image\Nữ\_ren207_log.txt"
"start $(Get-Date)" | Out-File $log -Encoding utf8
$renList = @(
  ,@('chính hơn hơn.png', 'Tập Thị - Chiến đấu.png')
  ,@('Tập Thị - Chiến đấu.png', 'Tập Thị - Chiến đấu 2.png')
  ,@('chính hơn.png', 'Tập Thị - Chiến đấu 3.png')
  ,@('Chính.png', 'Tập Thị - Chiến đấu 4.png')
  ,@('113ca799-3760-46d5-bba7-1bc88b690880.png', 'Tập Thị - Chiến đấu 5.png')
  ,@('7ad9a82b-d601-420b-86ab-5d2c1d94fbf1.png', 'Tập Thị - Chiến đấu 6.png')
  ,@('e0f1a6cf-44a6-4b94-8b01-dea63169d64f.png', 'Tập Thị - Chiến đấu 7.png')
)
$i = 0; $stage = @()
foreach ($r in $renList) { $src = Join-Path $dir $r[0]; if (!(Test-Path -LiteralPath $src)) { "MISSING $($r[0])" | Out-File $log -Append -Encoding utf8; continue }
  $tmp = Join-Path $dir ".tmp207_$i.png"; Move-Item -LiteralPath $src -Destination $tmp; $stage += ,@($tmp, (Join-Path $dir $r[1])); $i++ }
$ok = 0; foreach ($t in $stage) { if (Test-Path -LiteralPath $t[1]) { "CLASH $($t[1])" | Out-File $log -Append -Encoding utf8; continue }; Move-Item -LiteralPath $t[0] -Destination $t[1]; $ok++ }
"done OK $ok of $($renList.Count) $(Get-Date)" | Out-File $log -Append -Encoding utf8
Get-Content $log
