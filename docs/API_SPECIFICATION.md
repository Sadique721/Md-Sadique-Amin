# API & CLI Interface Specification

## 1. Enterprise FastAPI Control Plane (`integrations/enterprise_api_server.py`)
Start with:
```powershell
python sadique_cli.py api
```

| Method | Path | Response / Purpose |
| :--- | :--- | :--- |
| `GET` | `/health` | Service liveness & permanent avatar lock check |
| `GET` | `/` | Renders Stitch UI Launchpad (`web_launchpad.html`) |
| `GET` | `/studio` | Renders 3D Cephalometric WebGL Studio (`index.html`) |
| `GET` | `/avatar.jpg` | Streams exact untouched `727,797`-byte permanent portrait |
| `GET` | `/favicon.ico` | Multi-resolution workspace favicon |
| `GET` | `/api/enterprise/status` | Full diagnostics JSON across DI container + 6 upstream repos |
| `GET` | `/api/architecture/health` | `ServiceContainer` bindings, circuit breaker states & recent `DomainEvent`s |
| `GET` | `/api/analytics/summary` | 24-hour SQLite automation, production ledger & Postiz outbox metrics |
| `GET` | `/api/postiz/outbox` | Outbox queue counts + 36 Postiz provider count + connectivity status |
| `POST` | `/api/biometrics/verify` | JSON `{"image_path": "..."}` -> SFace 128-D cosine + 5-pt landmarks |

## 2. CLI Commands (`sadique_cli.py`)
- `python sadique_cli.py status` — Workspace paths, spec check, ref count, SQLite & clone count
- `python sadique_cli.py enterprise` — Live JSON telemetry for all 6 cloned upstream integrations
- `python sadique_cli.py architecture` — Prints DI container summary + runs dry-run 6-stage `EnterpriseSagaOrchestrator` probe
- `python sadique_cli.py localize` — Verifies MoneyPrinterTurbo `en`/`hi`/`hinglish` (`839` keys each, `0` CJK leaks)
- `python sadique_cli.py verify` — Executes `unittest discover -s tests`
- `python sadique_cli.py api` — Launches FastAPI Studio server on `127.0.0.1:8090`
