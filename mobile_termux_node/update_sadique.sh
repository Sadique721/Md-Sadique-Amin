#!/data/data/com.termux/files/usr/bin/bash
exec > /sdcard/DCIM/Md_Sadique_Amin/termux_update.log 2>&1
echo "=== Starting Md Sadique Amin Full Clean Sync ==="
date
pkill -9 -f "sadique_web_daemon.py"
pkill -9 -f "sadique_unified_service.py"
pkill -9 -f "sadique_daemon.py"
sleep 2

# Archive legacy shadowing files in ~
mkdir -p ~/legacy_shadow_backup 2>/dev/null
mv -f ~/build_chatgpt_style_html.py ~/legacy_shadow_backup/ 2>/dev/null
mv -f ~/sadique_web_daemon.py ~/legacy_shadow_backup/ 2>/dev/null
mv -f ~/topic_engine.py ~/legacy_shadow_backup/ 2>/dev/null
mv -f ~/sadique_catalog_engine.py ~/legacy_shadow_backup/ 2>/dev/null
mv -f ~/Sadique_Master_Production_Catalog.* ~/legacy_shadow_backup/ 2>/dev/null
rm -rf ~/__pycache__ 2>/dev/null

# Clean and refresh ~/sadique_mobile_ecosystem/
mkdir -p ~/sadique_mobile_ecosystem
rm -rf ~/sadique_mobile_ecosystem/*
rm -rf ~/sadique_mobile_ecosystem/.* 2>/dev/null
cp -rf /sdcard/DCIM/Md_Sadique_Amin/mobile_termux_node/* ~/sadique_mobile_ecosystem/
cp -f /sdcard/DCIM/Md_Sadique_Amin/Sadique_Master_Production_Catalog.* ~/sadique_mobile_ecosystem/
cp -f /sdcard/DCIM/Md_Sadique_Amin/avatar.png ~/sadique_mobile_ecosystem/

cd ~/sadique_mobile_ecosystem
python3 -c "import build_chatgpt_style_html; print('Verified build_chatgpt_style_html from:', build_chatgpt_style_html.__file__, 'chars:', len(open(build_chatgpt_style_html.__file__).read()))"
python3 -c "import sadique_web_daemon; print('Verified sadique_web_daemon from:', sadique_web_daemon.__file__, 'chars:', len(open(sadique_web_daemon.__file__).read()))"
nohup python3 sadique_unified_service.py > /sdcard/DCIM/Md_Sadique_Amin/sadique_daemon.log 2>&1 &
echo "Unified Service Started with PID: $!"
echo "=== Clean Sync Complete ==="
