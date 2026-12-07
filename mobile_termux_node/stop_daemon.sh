#!/data/data/com.termux/files/usr/bin/bash
# Stop Md Sadique Amin Unified Service
pkill -9 -f "sadique_unified_service.py" 2>/dev/null
pkill -9 -f "sadique_daemon.py" 2>/dev/null
pkill -9 -f "sadique_web_daemon.py" 2>/dev/null
termux-wake-unlock 2>/dev/null
echo "[+] Md Sadique Amin services stopped & Termux wake-lock released."
