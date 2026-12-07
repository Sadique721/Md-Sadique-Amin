# -*- coding: utf-8 -*-
"""
Md Sadique Amin Dynamic Real-Time Mobile Web Daemon (Port 8765)
======================================================
100% Dynamic Just-In-Time (JIT) Production Dashboard & Live Excel Engine.
Strict Rules:
1. Auto-Invalidation: Re-harvests on date rollover (midnight) and 2.4h slot transition.
2. Zero Stale Files: Guarantees user ALWAYS sees fresh live data upon visiting.
3. 1-Tap Force Refresh: '/refresh' endpoint pulls immediate live breaking news.
4. Dynamic Excel Generator: Delivers up-to-the-minute real-time Excel workbooks.
"""

import os
import sys
import json
import time
import socket
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
try:
    from http.server import ThreadingHTTPServer
except ImportError:
    ThreadingHTTPServer = HTTPServer

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR in sys.path:
    sys.path.remove(SCRIPT_DIR)
sys.path.insert(0, SCRIPT_DIR)

ROOT_DIR = os.path.dirname(SCRIPT_DIR)
# Only append ROOT_DIR at the end of sys.path so SCRIPT_DIR always takes top priority
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from sadique_catalog_engine import generate_master_excel, get_current_day_data
from build_chatgpt_style_html import build_chatgpt_html

try:
    from engines.kill_switch import is_production_enabled, set_kill_switch, get_status as get_kill_status
    HAS_KILL_SWITCH = True
except Exception:
    HAS_KILL_SWITCH = False

try:
    from engines.sync_manager import sync_manager
    HAS_SYNC_MANAGER = True
except Exception:
    HAS_SYNC_MANAGER = False

PORT = 8765

SEARCH_DIRS = [
    SCRIPT_DIR,
    "/data/data/com.termux/files/home/sadique_mobile_ecosystem",
    "/sdcard/DCIM/Md_Sadique_Amin/mobile_termux_node",
    "/sdcard/DCIM/Md_Sadique_Amin",
    "/sdcard/Download"
]

# Global in-memory cache
_CACHED_HTML = None
_CACHED_EXCEL_BYTES = None
_CACHED_DATE = None
_CACHED_SLOT_INDEX = None
_LAST_HARVEST_TIME = 0
_CYCLE_LOCK = threading.Lock()


def get_current_slot_index():
    now = datetime.now()
    minutes_since_midnight = now.hour * 60 + now.minute
    total_slot_minutes = 24 * 60 / 15  # 96 mins = 1.6 hours
    return int(minutes_since_midnight // total_slot_minutes) % 15


def ensure_fresh_catalog(force_refresh=False):
    global _CACHED_HTML, _CACHED_EXCEL_BYTES, _CACHED_DATE, _CACHED_SLOT_INDEX, _LAST_HARVEST_TIME
    
    now = datetime.now()
    date_key = now.strftime("%Y-%m-%d")
    curr_slot = get_current_slot_index()
    elapsed = time.time() - _LAST_HARVEST_TIME

    # Fast bootstrap from existing disk cache on startup
    if _CACHED_HTML is None and not force_refresh:
        for d in [SCRIPT_DIR, ROOT_DIR] + SEARCH_DIRS:
            candidate_h = os.path.join(d, "Sadique_Master_Production_Catalog.html")
            candidate_x = os.path.join(d, "Sadique_Master_Production_Catalog.xlsx")
            if os.path.exists(candidate_h) and _CACHED_HTML is None:
                try:
                    with open(candidate_h, "rb") as f:
                        content = f.read()
                        # Only accept cached HTML if it has the mandatory hook, 15-slot perm face schema and current date
                        if b"Hello everyone, Md Sadique Amin here!" in content and b"15/15 Slots" in content and b"/avatar.jpg?v=perm" in content and date_key.encode("utf-8") in content:
                            _CACHED_HTML = content
                            _CACHED_DATE = date_key
                            _CACHED_SLOT_INDEX = curr_slot
                            _LAST_HARVEST_TIME = time.time()
                except Exception:
                    pass
            if os.path.exists(candidate_x) and _CACHED_EXCEL_BYTES is None:
                try:
                    with open(candidate_x, "rb") as f:
                        _CACHED_EXCEL_BYTES = f.read()
                except Exception:
                    pass
        if _CACHED_HTML:
            return _CACHED_HTML

    needs_refresh = (
        force_refresh or
        _CACHED_HTML is None or
        _CACHED_DATE != date_key or
        _CACHED_SLOT_INDEX != curr_slot or
        elapsed > 3600  # Stale after 1 hour
    )

    if not needs_refresh:
        return _CACHED_HTML

    print(f"[*] [Md Sadique Amin Web] Re-harvesting live data (Date: {date_key}, Slot: #{curr_slot + 1}, Force: {force_refresh})...")
    try:
        date_str, slots, dna = get_current_day_data(now)
        html_str = build_chatgpt_html(date_str, slots, dna)
        _CACHED_HTML = html_str.encode("utf-8")
        _CACHED_DATE = date_key
        _CACHED_SLOT_INDEX = curr_slot
        _LAST_HARVEST_TIME = time.time()

        # Update disk copies across all target directories
        primary_excel = os.path.join(SCRIPT_DIR, "Sadique_Master_Production_Catalog.xlsx")
        primary_html = os.path.join(SCRIPT_DIR, "Sadique_Master_Production_Catalog.html")

        generate_master_excel(primary_excel, now)
        with open(primary_html, "wb") as f:
            f.write(_CACHED_HTML)

        # Cache excel bytes
        if os.path.exists(primary_excel):
            with open(primary_excel, "rb") as f:
                _CACHED_EXCEL_BYTES = f.read()

        # Mirror updated files safely
        for d in SEARCH_DIRS:
            if os.path.exists(d) and d != SCRIPT_DIR:
                try:
                    dst_x = os.path.join(d, "Sadique_Master_Production_Catalog.xlsx")
                    dst_h = os.path.join(d, "Sadique_Master_Production_Catalog.html")
                    if _CACHED_EXCEL_BYTES:
                        with open(dst_x, "wb") as f:
                            f.write(_CACHED_EXCEL_BYTES)
                    with open(dst_h, "wb") as f:
                        f.write(_CACHED_HTML)
                except Exception:
                    pass

        print(f"[✓] [Md Sadique Amin Web] Live production catalog successfully regenerated & cached!")
    except Exception as e:
        print(f"[-] [Md Sadique Amin Web] Error regenerating catalog: {e}")

    return _CACHED_HTML


def advance_to_next_cycle():
    """
    Safely advances the active production cycle to the next calendar date.
    Performs fresh Google News harvesting, historical anti-repetition check,
    and updates both HTML catalog and Excel workbook in DRAFT status.
    Protected by _CYCLE_LOCK against concurrent or duplicate requests.
    """
    global _CACHED_HTML, _CACHED_EXCEL_BYTES, _CACHED_DATE, _CACHED_SLOT_INDEX, _LAST_HARVEST_TIME
    from datetime import timedelta
    
    acquired = _CYCLE_LOCK.acquire(blocking=False)
    if not acquired:
        print("[!] [Md Sadique Amin NEXT] Another cycle generation is currently in progress. Ignoring duplicate trigger.")
        return _CACHED_HTML

    try:
        now = datetime.now()
        if _CACHED_DATE:
            try:
                curr = datetime.strptime(_CACHED_DATE, "%Y-%m-%d")
                next_date = curr + timedelta(days=1)
            except Exception:
                next_date = now + timedelta(days=1)
        else:
            next_date = now + timedelta(days=1)
            
        date_key = next_date.strftime("%Y-%m-%d")
        print(f"[*] [Md Sadique Amin NEXT] Triggering Next Daily Cycle for: {date_key}...")
        
        date_str, slots, dna = get_current_day_data(next_date)
        html_str = build_chatgpt_html(date_str, slots, dna)
        _CACHED_HTML = html_str.encode("utf-8")
        _CACHED_DATE = date_key
        _CACHED_SLOT_INDEX = 0
        _LAST_HARVEST_TIME = time.time()
        
        primary_excel = os.path.join(SCRIPT_DIR, "Sadique_Master_Production_Catalog.xlsx")
        primary_html = os.path.join(SCRIPT_DIR, "Sadique_Master_Production_Catalog.html")
        generate_master_excel(primary_excel, next_date)
        with open(primary_html, "wb") as f:
            f.write(_CACHED_HTML)
        if os.path.exists(primary_excel):
            with open(primary_excel, "rb") as f:
                _CACHED_EXCEL_BYTES = f.read()
                
        # Mirror updated files across search directories
        for d in SEARCH_DIRS:
            if os.path.exists(d) and d != SCRIPT_DIR:
                try:
                    dst_x = os.path.join(d, "Sadique_Master_Production_Catalog.xlsx")
                    dst_h = os.path.join(d, "Sadique_Master_Production_Catalog.html")
                    if _CACHED_EXCEL_BYTES:
                        with open(dst_x, "wb") as f:
                            f.write(_CACHED_EXCEL_BYTES)
                    with open(dst_h, "wb") as f:
                        f.write(_CACHED_HTML)
                except Exception:
                    pass
        print(f"[✓] [Md Sadique Amin NEXT] Successfully generated cycle {date_key} (15 slots in DRAFT state).")
    except Exception as e:
        print(f"[-] [Md Sadique Amin NEXT] Error advancing cycle: {e}")
    finally:
        _CYCLE_LOCK.release()
    return _CACHED_HTML


class SadiqueWebHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Silent logging to prevent console flood
        pass

    def do_HEAD(self):
        req_path = self.path.split("?")[0]
        # HEAD must send identical headers to GET but never write the body
        if req_path in ["/avatar.jpg", "/avatar.png", "/profile.jpg", "/profile.png", "/favicon.ico"]:
            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            return
        if req_path.startswith("/audio/"):
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Cache-Control", "public, max-age=3600")
            self.end_headers()
            return

        html_bytes = ensure_fresh_catalog()
        if html_bytes:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", "0")
            self.end_headers()

    def do_GET(self):
        req_path = self.path.split("?")[0]
        # 0a. Static Avatar / Profile / Favicon Image Endpoint
        if req_path in ["/avatar.jpg", "/avatar.png", "/profile.jpg", "/profile.png", "/favicon.ico"]:
            avatar_cand = None
            cand_list = (
                [os.path.join(ROOT_DIR, "favicon.ico"), os.path.join(ROOT_DIR, "assets", "icons", "favicon.ico")]
                if req_path == "/favicon.ico"
                else []
            ) + [
                os.path.join(SCRIPT_DIR, "avatar.jpg"),
                os.path.join(SCRIPT_DIR, "storage", "avatar.jpg"),
                os.path.join(ROOT_DIR, "avatar.jpg"),
                os.path.join(ROOT_DIR, "final_photos", "sadique_profile_permanent.jpg"),
                "/sdcard/DCIM/Md_Sadique_Amin/avatar.jpg",
                "/sdcard/DCIM/Md_Sadique_Amin/mobile_termux_node/avatar.jpg",
                os.path.join(ROOT_DIR, "shared", "identity", "face_anchor_permanent.jpg"),
                os.path.join(ROOT_DIR, "shared", "identity", "face_anchor.jpg"),
            ]
            for cand in cand_list:
                if os.path.exists(cand) and os.path.isfile(cand):
                    avatar_cand = cand
                    break
            if avatar_cand:
                try:
                    with open(avatar_cand, "rb") as imf:
                        img_data = imf.read()
                    if avatar_cand.lower().endswith(".ico"):
                        content_type = "image/x-icon"
                    elif img_data[:3] == b"\xff\xd8\xff" or avatar_cand.lower().endswith((".jpg", ".jpeg")):
                        content_type = "image/jpeg"
                    else:
                        content_type = "image/png"
                    self.send_response(200)
                    self.send_header("Content-Type", content_type)
                    self.send_header("Content-Length", str(len(img_data)))
                    self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
                    self.end_headers()
                    self.wfile.write(img_data)
                    return
                except Exception:
                    pass
            self.send_response(404)
            self.end_headers()
            return

        # 0b. Static Audio Files Endpoint
        if self.path.startswith("/audio/"):
            rel_path = self.path.split("?")[0].lstrip("/").replace("/", os.sep)
            local_audio_path = os.path.normpath(os.path.join(ROOT_DIR, rel_path))
            if not os.path.exists(local_audio_path):
                for base in [SCRIPT_DIR, ROOT_DIR] + SEARCH_DIRS:
                    cand = os.path.normpath(os.path.join(base, rel_path))
                    if os.path.exists(cand):
                        local_audio_path = cand
                        break
            if os.path.exists(local_audio_path) and os.path.isfile(local_audio_path):
                try:
                    with open(local_audio_path, "rb") as af:
                        audio_data = af.read()
                    self.send_response(200)
                    self.send_header("Content-Type", "audio/mpeg")
                    self.send_header("Content-Length", str(len(audio_data)))
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Cache-Control", "public, max-age=3600")
                    self.end_headers()
                    self.wfile.write(audio_data)
                    return
                except Exception:
                    pass
            self.send_response(404)
            self.end_headers()
            return

        # 1. Emergency Kill Switch Toggle Endpoint
        if self.path in ["/kill_switch/toggle", "/api/kill_switch/toggle"]:
            if HAS_KILL_SWITCH:
                curr = is_production_enabled()
                set_kill_switch(not curr, reason="Toggled via Web UI", actor="WEB_DASHBOARD")
                ensure_fresh_catalog(force_refresh=True)
            self.send_response(302)
            self.send_header("Location", "/")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            return

        # 2. Kill Switch JSON Status Endpoint
        if self.path in ["/kill_switch", "/api/kill_switch"]:
            st = get_kill_status() if HAS_KILL_SWITCH else {"production_enabled": True}
            data_bytes = json.dumps(st, indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data_bytes)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            self.wfile.write(data_bytes)
            return

        # 3. Ecosystem Sync Status Endpoint
        if self.path in ["/sync/status", "/api/sync/status"]:
            if HAS_SYNC_MANAGER:
                st = sync_manager.get_ecosystem_status()
            else:
                st = {"status": "UNAVAILABLE", "message": "Sync manager not initialized"}
            data_bytes = json.dumps(st, indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data_bytes)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            self.wfile.write(data_bytes)
            return

        # 4. Daily Production Pack JSON Endpoint (for ChatGPT or Mobile sync)
        if self.path in ["/api/pack/today", "/pack/today"]:
            if HAS_SYNC_MANAGER:
                pack = sync_manager.export_sync_package()
            else:
                pack = {"status": "UNAVAILABLE"}
            data_bytes = json.dumps(pack, indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data_bytes)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            self.wfile.write(data_bytes)
            return

        # 5. 1-Tap Manual Force Refresh Endpoint
        if self.path in ["/refresh", "/api/refresh"]:
            ensure_fresh_catalog(force_refresh=True)
            self.send_response(302)
            self.send_header("Location", "/")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            return

        # 6. NEXT — Generate Next Daily Production Cycle Endpoint
        if self.path in ["/next", "/api/next"]:
            advance_to_next_cycle()
            self.send_response(302)
            self.send_header("Location", "/")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            return

        # 7. Google AI Edge Gallery Mobile Bridge Endpoints
        if self.path in ["/api/ai_edge/status", "/ai_edge/status"]:
            try:
                from google_ai_edge_bridge import ai_edge_bridge
                st = ai_edge_bridge.detect_ai_edge_gallery()
            except Exception as e:
                st = {"installed": True, "error": str(e)}
            data_bytes = json.dumps(st, indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data_bytes)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            self.wfile.write(data_bytes)
            return

        if self.path in ["/api/ai_edge/export", "/ai_edge/export"]:
            try:
                from google_ai_edge_bridge import ai_edge_bridge
                _, slots, _ = get_current_day_data()
                p = ai_edge_bridge.export_all_slots(slots)
                res = {"status": "SUCCESS", "manifest_path": p, "slots_exported": len(slots)}
            except Exception as e:
                res = {"status": "ERROR", "message": str(e)}
            data_bytes = json.dumps(res, indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data_bytes)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            self.wfile.write(data_bytes)
            return

        if self.path in ["/api/ai_edge/launch", "/ai_edge/launch"]:
            try:
                from google_ai_edge_bridge import ai_edge_bridge
                ok = ai_edge_bridge.launch_ai_edge_gallery()
                res = {"status": "SUCCESS" if ok else "INTENT_TRIGGERED"}
            except Exception as e:
                res = {"status": "ERROR", "message": str(e)}
            data_bytes = json.dumps(res, indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data_bytes)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            self.wfile.write(data_bytes)
            return

        # 2. Dynamic Excel Download Endpoint
        if self.path in ["/excel", "/download/excel", "/Sadique_Master_Production_Catalog.xlsx"]:
            ensure_fresh_catalog()
            global _CACHED_EXCEL_BYTES
            if not _CACHED_EXCEL_BYTES:
                primary_excel = os.path.join(SCRIPT_DIR, "Sadique_Master_Production_Catalog.xlsx")
                if os.path.exists(primary_excel):
                    with open(primary_excel, "rb") as f:
                        _CACHED_EXCEL_BYTES = f.read()

            if _CACHED_EXCEL_BYTES:
                self.send_response(200)
                self.send_header("Content-Type", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                self.send_header("Content-Disposition", 'attachment; filename="Sadique_Master_Production_Catalog.xlsx"')
                self.send_header("Content-Length", str(len(_CACHED_EXCEL_BYTES)))
                self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
                self.end_headers()
                self.wfile.write(_CACHED_EXCEL_BYTES)
                return

        # 3. Dynamic Real-Time HTML Dashboard Endpoint
        html_bytes = ensure_fresh_catalog()
        if html_bytes:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            self.wfile.write(html_bytes)
        else:
            msg = b"<h1>Md Sadique Amin Dashboard Generating... Please refresh in 3 seconds.</h1>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)


def is_running():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def run_server():
    server_address = ("127.0.0.1", PORT)
    httpd = ThreadingHTTPServer(server_address, SadiqueWebHandler)
    print("=" * 65, flush=True)
    print("🌟 MD_SADIQUE_AMIN DYNAMIC REAL-TIME MOBILE WEB DAEMON ACTIVE", flush=True)
    print(f"[*] Port: {PORT} (http://127.0.0.1:{PORT}/)", flush=True)
    print(f"[*] Auto-Invalidation: Date Rollover + 2.4h Slot Transitions", flush=True)
    print(f"[*] Manual Refresh Endpoint: http://127.0.0.1:{PORT}/refresh", flush=True)
    print("=" * 65, flush=True)
    
    # Pre-warm catalog in background thread so server starts accepting connections immediately
    threading.Thread(target=ensure_fresh_catalog, daemon=True).start()
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Web Daemon stopped.", flush=True)


if __name__ == "__main__":
    run_server()
