# HydraFerm AI development status

This repository is currently a Flask/SQLite AgriSmart prototype. The requested Next.js/FastAPI/PostgreSQL platform is not yet implemented; this file tracks verified incremental work and explicitly avoids presenting planned features as operational.

## Verified foundation

- Added a pure Python daily irrigation baseline using `ETc = ET0 × Kc`, effective rainfall, optional soil-water contribution, irrigation efficiency, and explicit mm-to-m³/litre conversion.
- Added `POST /api/v1/irrigation/recommendations`, protected by the existing Flask login system, with request validation and clear input errors.
- Added unit and API tests for volume conversion, rainfall offsets, coefficient source requirements, invalid inputs, authentication, and request validation.
- Added the baseline methodology and current limitations in `docs/IRRIGATION_BASELINE.md`.

## Not yet implemented

Next.js frontend, FastAPI service, PostgreSQL/PostGIS, farm/field ownership models, live weather integration, dataset ingestion/versioning, validated ML training, model registry, multilingual UI, IoT ingestion, production deployment, and end-to-end farmer workflow.

## Important data-quality note

The existing crop classifier trains from rule-generated synthetic labels. It is a software demonstration only and must not be described as a model validated on measured agricultural outcomes. No irrigation model is trained or called by the new baseline endpoint.

## Verification

```bash
python -m unittest -v
```
