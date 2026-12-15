# ONE-TIME: puts the Line Order service-licence signing key on the server (admin page, Line Order tab).
# The key stays on the PC (Arduino\_private\lineorder_licence_private.key) and goes only to /etc/servmod/lineorder_licence.key.
# Run it after the lineorder branch is merged into main and deployed (about 1 minute after the merge).
$ErrorActionPreference = "Stop"
$srv = "root@167.233.108.235"; $key = "$env:USERPROFILE\.ssh\id_ed25519"
$path = "$env:USERPROFILE\Desktop\Arduino\_private\lineorder_licence_private.key"
if (-not (Test-Path $path)) { $path = (Read-Host "Full path of lineorder_licence_private.key").Trim('"').Trim() }
if (-not (Select-String -Quiet -Path $path -Pattern "BEGIN PRIVATE KEY")) { throw "this is not the Line Order key file" }
scp -i $key $path "${srv}:/etc/servmod/lineorder_licence.key"
ssh -i $key $srv "chown root:servmod /etc/servmod/lineorder_licence.key; chmod 640 /etc/servmod/lineorder_licence.key; ls -l /etc/servmod/lineorder_licence.key"
Write-Host "`nDone. Open https://servmod.com/account/ > Admin > Line Order: the public key must start with MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEbo9J" -ForegroundColor Green
