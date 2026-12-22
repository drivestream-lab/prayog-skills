---
contract-version: 3
skill: plan-build
---

# INIT-SHOP-012

## manifest
```json
{"item": "INIT-SHOP-012", "covers": ["shop-api", "shop-web"], "order": [{"repo": "shop-api", "wave": 1}, {"repo": "shop-web", "wave": 1, "after": [{"repo": "shop-api", "wave": 1}]}, {"repo": "shop-api", "wave": 2}]}
```
