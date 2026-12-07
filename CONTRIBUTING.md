# Contributing Guide (`Md-Sadique-Amin`)

1. **Maintain Isolation:** Never introduce cross-project symlinks, shared databases, or company (`KTPL`) credentials into this repository.
2. **Preserve Canonical Identity:** Never alter `final_photos/sadique_profile_permanent.jpg` or synthesize facial features via geometric drawing primitives.
3. **Architecture Boundaries:** Define new subsystem abstractions inside `core/contracts.py`, bind implementations in `core/container.py`, and guard external I/O with `core/resilience.py` (`CircuitBreaker`).
4. **Verify Before Push:**
   ```powershell
   python sadique_cli.py architecture
   python -m unittest discover -s tests -v
   ```
