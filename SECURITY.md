# Security & Identity Governance Policy

## 1. Credential & Secret Isolation
- Secrets (`secrets/meta_credentials.json`, `secrets/postiz_config.json`, `.env*`, OAuth tokens) are strictly excluded via `.gitignore` and never committed to source control.
- Copy `secrets/meta_credentials.template.json` locally when configuring runtime tokens.

## 2. Biometric & Synthetic Media Compliance
- `final_photos/sadique_profile_permanent.jpg` is protected by immutable SHA-256 verification (`6c80afb1a6b6680e7308d2ab82443fc4ef8fb0ab3eb6890d8eca8c3e86ad5f5c`).
- All synthetic publications enforce `#AIGenerated` & `#VirtualCreator` transparency tags via `shared/qa/consistency_gate.py`.

## 3. Repository Separation Policy
- This repository (`Sadique721/Md-Sadique-Amin`) is strictly isolated personal software by Md Sadique Amin. No company (`KTPL`) or external creator assets are mixed here.

## Reporting Issues
Contact **Md Sadique Amin** at `mdsadiqueamin721786@gmail.com`.
