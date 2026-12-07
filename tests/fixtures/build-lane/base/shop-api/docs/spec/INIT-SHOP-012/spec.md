---
contract-version: 3
skill: write-spec
skill-version: 3.0.0-rc.8
kind: initiative
repo: example-org/shop-api
role: tech-lead
lane: spec
---

# Spec — INIT-SHOP-012

## behaviour
BEH-01 (REQ-01): `GET /suggest` returns up to five names that start with the typed prefix. BEH-02 (REQ-02): an empty prefix returns an empty list. BEH-03 (REQ-03): repeated prefixes are served from a cache.

## interfaces
CTR-01 (provider): `GET /suggest?q=<prefix>`.
