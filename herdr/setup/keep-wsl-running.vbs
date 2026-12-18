' Windows only, for herdr in WSL. Starts your default WSL distro at every Windows logon and keeps it
' running, so systemd starts herdr-server.service with no window open. Put a copy in the Startup
' folder (Win+R, shell:startup). For another distro, add -d NAME after wsl.exe (wsl.exe -l -v).
' It runs at logon: after a power cut or a manual restart, nothing starts until you sign in.
CreateObject("WScript.Shell").Run "C:\Windows\System32\wsl.exe --exec sleep infinity", 0, False
