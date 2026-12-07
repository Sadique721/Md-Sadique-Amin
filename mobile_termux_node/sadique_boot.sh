#!/data/data/com.termux/files/usr/bin/bash
# ==============================================================
# MD_SADIQUE_AMIN AUTO-BOOT SCRIPT (Termux:Boot)
# Runs automatically when mobile boots/restarts.
# ==============================================================

# Wait for system services to settle
sleep 15

# Connect local ADB
/data/data/com.termux/files/usr/bin/adb connect 127.0.0.1:5555 >/dev/null 2>&1

# Start Md Sadique Amin 24/7 Daemon
bash /data/data/com.termux/files/home/sadique_mobile_ecosystem/start_daemon.sh
