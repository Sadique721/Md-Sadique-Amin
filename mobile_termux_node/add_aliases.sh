#!/data/data/com.termux/files/usr/bin/bash
# Md Sadique Amin Aliases + Shortcut Setup — add to .bashrc
cat >> /data/data/com.termux/files/home/.bashrc << 'MD_SADIQUE_AMIN_ALIASES'

# ===================== MD_SADIQUE_AMIN ECOSYSTEM SHORTCUTS =====================
alias sadique-start='bash /data/data/com.termux/files/home/sadique_mobile_ecosystem/start_daemon.sh'
alias sadique-stop='bash /data/data/com.termux/files/home/sadique_mobile_ecosystem/stop_daemon.sh'
alias sadique-status='bash /data/data/com.termux/files/home/sadique_mobile_ecosystem/status.sh'
alias sadique-test='python3 /data/data/com.termux/files/home/sadique_mobile_ecosystem/test_suite.py'
alias sadique-log='tail -f /sdcard/DCIM/Md_Sadique_Amin/sadique_daemon.log'
alias cd-sadique='cd /data/data/com.termux/files/home/sadique_mobile_ecosystem'
# ======================================================================
MD_SADIQUE_AMIN_ALIASES

echo "[OK] Md Sadique Amin shortcuts added to .bashrc"
grep -c "sadique-start" /data/data/com.termux/files/home/.bashrc && echo "[OK] Verified in .bashrc"
