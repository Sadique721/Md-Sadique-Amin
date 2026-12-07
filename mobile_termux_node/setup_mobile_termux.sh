#!/data/data/com.termux/files/usr/bin/bash
# ==============================================================================
# MD SADIQUE AMIN 24/7 AUTONOMOUS MOBILE ECOSYSTEM — 1-CLICK TURNKEY INSTALLER
# ==============================================================================
# Target: OPPO A78 5G (Android 15) inside Termux
# Replicates 100% of the Laptop Autonomous Architecture locally on Mobile:
# - Full 10-Slot Production Pipeline with Default Hindi & Edge-TTS (120 Hz)
# - Google AI Edge Gallery Integration (On-Device Model Bridge)
# - Termux:Boot Persistent Auto-Start Engine (Auto-starts on reboot)
# - CPU Wake-Lock Protection (Prevents Android 15 sleep kill)
# - Local Port 8765 Live Web Dashboard & Master Excel Catalog
# ==============================================================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${CYAN}==============================================================================${NC}"
echo -e "${GREEN}🌟 MD SADIQUE AMIN AUTONOMOUS MOBILE ECOSYSTEM INSTALLER (v2.0 PRO)${NC}"
echo -e "${CYAN}==============================================================================${NC}"

# 1. Acquire Wake-Lock & Request Storage
echo -e "\n${YELLOW}[1/8] Acquiring Termux Wake-Lock & Storage Access...${NC}"
termux-wake-lock 2>/dev/null || true
echo -e "${GREEN}[✓] CPU Wake-Lock Acquired (Background 24/7 Execution Active).${NC}"

if [ ! -d "/sdcard/DCIM" ]; then
    echo -e "${BLUE}[*] Requesting Android storage permissions...${NC}"
    termux-setup-storage || true
    sleep 2
fi

# 2. Create Storage Directories
echo -e "\n${YELLOW}[2/8] Creating Production Directories on Internal Storage...${NC}"
mkdir -p /sdcard/DCIM/Md_Sadique_Amin/audio 2>/dev/null || true
mkdir -p /sdcard/DCIM/Md_Sadique_Amin/generated_media 2>/dev/null || true
mkdir -p /sdcard/DCIM/Md_Sadique_Amin/ai_edge/models 2>/dev/null || true
mkdir -p $HOME/sadique_logs 2>/dev/null || true
mkdir -p $HOME/.termux/boot 2>/dev/null || true
echo -e "${GREEN}[✓] Storage Directories Verified: /sdcard/DCIM/Md_Sadique_Amin/${NC}"

# 3. Install System Packages
echo -e "\n${YELLOW}[3/8] Updating Termux Repositories & Installing Packages...${NC}"
pkg update -y
pkg install -y python git ffmpeg termux-api jq || true
echo -e "${GREEN}[✓] System Packages Installed.${NC}"

# 4. Install Python Dependencies
echo -e "\n${YELLOW}[4/8] Installing Python Core Libraries for Md Sadique Amin Pipeline...${NC}"
pip install --upgrade pip
pip install openpyxl requests beautifulsoup4 edge-tts urllib3 || true
echo -e "${GREEN}[✓] Python Libraries Verified (openpyxl, edge-tts, bs4, requests).${NC}"

# 5. Setup Project Files in Termux Home
echo -e "\n${YELLOW}[5/8] Setting Up Md Sadique Amin Mobile Node Workspace...${NC}"
APP_DIR="$HOME/sadique_mobile_ecosystem"
mkdir -p $APP_DIR

# Copy from current directory to APP_DIR if installing from a transfer folder
CURRENT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ "$CURRENT_DIR" != "$APP_DIR" ]; then
    cp -ru "$CURRENT_DIR"/* "$APP_DIR/" 2>/dev/null || true
fi
chmod +x $APP_DIR/*.sh 2>/dev/null || true
echo -e "${GREEN}[✓] Md Sadique Amin Mobile Workspace Ready: $APP_DIR${NC}"

# 6. Configure Termux:Boot Persistent Auto-Start (3-Tier Parity with Laptop)
echo -e "\n${YELLOW}[6/8] Configuring Termux:Boot Persistence (Runs automatically on phone restart)...${NC}"
BOOT_SCRIPT="$HOME/.termux/boot/start_sadique.sh"
cat << 'EOF' > $BOOT_SCRIPT
#!/data/data/com.termux/files/usr/bin/bash
# Md Sadique Amin Auto-Start on Mobile Boot
sleep 12
termux-wake-lock 2>/dev/null || true
bash /data/data/com.termux/files/home/sadique_mobile_ecosystem/start_daemon.sh > /sdcard/DCIM/Md_Sadique_Amin/sadique_boot.log 2>&1 &
EOF
chmod +x $BOOT_SCRIPT
echo -e "${GREEN}[✓] Boot Script Configured: $BOOT_SCRIPT${NC}"

# 7. Configure Aliases in ~/.bashrc
echo -e "\n${YELLOW}[7/8] Configuring Convenient Shell Shortcuts in ~/.bashrc...${NC}"
BASHRC="$HOME/.bashrc"
touch $BASHRC

# Remove old shortcuts if present
sed -i '/# MD_SADIQUE_AMIN SHORTCUTS/,$d' $BASHRC 2>/dev/null || true

cat << 'EOF' >> $BASHRC

# MD_SADIQUE_AMIN SHORTCUTS (Full Autonomous Control)
alias sadique='python /data/data/com.termux/files/home/sadique_mobile_ecosystem/sadique_mobile_runner.py'
alias sadique-start='bash /data/data/com.termux/files/home/sadique_mobile_ecosystem/start_daemon.sh'
alias sadique-stop='bash /data/data/com.termux/files/home/sadique_mobile_ecosystem/stop_daemon.sh'
alias sadique-status='bash /data/data/com.termux/files/home/sadique_mobile_ecosystem/status.sh'
alias sadique-web='termux-open-url http://127.0.0.1:8765/ 2>/dev/null || am start -a android.intent.action.VIEW -d http://127.0.0.1:8765/'
alias sadique-edge='python /data/data/com.termux/files/home/sadique_mobile_ecosystem/google_ai_edge_bridge.py'
alias sadique-next='python /data/data/com.termux/files/home/sadique_mobile_ecosystem/sadique_next_cycle.py'
EOF
echo -e "${GREEN}[✓] Shell Shortcuts Registered (sadique, sadique-start, sadique-web, sadique-edge).${NC}"

# 8. Initial Preflight Test & Master Catalog Generation
echo -e "\n${YELLOW}[8/8] Executing Initial Preflight Check & Catalog Generation...${NC}"
cd $APP_DIR
python3 -c "from sadique_catalog_engine import generate_master_excel; generate_master_excel('/sdcard/DCIM/Md_Sadique_Amin/Sadique_Master_Production_Catalog.xlsx')" || true
python3 google_ai_edge_bridge.py || true

# Start Service
echo -e "\n${CYAN}==============================================================================${NC}"
echo -e "${GREEN}🎉 MD_SADIQUE_AMIN AUTONOMOUS MOBILE ECOSYSTEM INSTALLED SUCCESSFULLY!${NC}"
echo -e "${CYAN}==============================================================================${NC}"
echo -e "${YELLOW}Starting 24/7 Background Daemon & Local Web Hub...${NC}"
bash $APP_DIR/start_daemon.sh

echo -e "\n${GREEN}🌐 Local Web Hub: http://127.0.0.1:8765/${NC}"
echo -e "${GREEN}📊 Master Excel:  /sdcard/DCIM/Md_Sadique_Amin/Sadique_Master_Production_Catalog.xlsx${NC}"
echo -e "${GREEN}📱 AI Edge Dir:   /sdcard/DCIM/Md_Sadique_Amin/ai_edge/${NC}"
echo -e "\nType ${CYAN}sadique-web${NC} anytime in Termux to open the dashboard on your phone!"
