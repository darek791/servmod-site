@echo off
rem Read-only diagnosis: why the nginx redirects from the repo are not live. Shows sync log and the nginx -t error for the repo config.
set "SRV=root@167.233.108.235"
set "KEY=%USERPROFILE%\.ssh\id_ed25519"
ssh -i "%KEY%" %SRV% "grep -i nginx /var/log/servmod-sync.log | tail -5; echo ---; cd /var/lib/servmod-repo && git log --oneline -1; cp /etc/nginx/sites-available/servmod /tmp/servmod.live; cp nginx/servmod.conf /etc/nginx/sites-available/servmod; nginx -t 2>&1; cp /tmp/servmod.live /etc/nginx/sites-available/servmod; echo --- live config restored; nginx -t 2>&1 | tail -1"
echo.
echo Send a screenshot of this window to Claude.
pause
