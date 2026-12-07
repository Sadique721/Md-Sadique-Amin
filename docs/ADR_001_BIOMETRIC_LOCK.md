# ADR-001: Immutable SHA-256 Profile Portrait & ONNX YuNet/SFace Biometric Gate

- **Status:** Accepted
- **Date:** 2026-12-07

## Context
Earlier versions relied on a naive `128x128` RGB histogram dot product (`shared/qa/face_gate.py`) and permitted multiple unverified portrait variations across adapters and web templates. A single canonical likeness was also compromised in early syntheses when OpenCV geometric drawing altered skin/neck pixels.

## Decision
1. Lock exact untouched `1024x1024` JPEG (`727,797` bytes, SHA-256 `6c80afb1a6b6680e7308d2ab82443fc4ef8fb0ab3eb6890d8eca8c3e86ad5f5c`) at `final_photos/sadique_profile_permanent.jpg`.
2. Enforce verification via adaptive ONNX **YuNet (`face_detection_yunet_2023mar.onnx`) + SFace 128-D (`face_recognition_sface_2021dec.onnx`)** combined with **InstantID-inspired 5-point anatomical keypoints** and **InsightFace ArcFace affine alignment** (`integrations/biometric_enterprise_gate.py`).
3. Prohibit procedural pixel drawing on facial geometry; delegate creative variations strictly to Google Gemini native image synthesis (`gemini-3.1-flash-image`) anchored to the immutable portrait.

## Consequences
- Every adapter, HTML studio, mobile Termux node, and test suite shares identical verified byte integrity (`self_cosine: 1.0`, `centroid: 0.7794`).
