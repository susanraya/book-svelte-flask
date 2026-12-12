# Deployment Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start how-it-deploys -->
Pushes to `main` run `.github/workflows/deploy.yml`, which builds the API image (if there is a backend) and deploys the SPA to AWS Amplify. Commits touching only `docs/sdlc/**` don't deploy. Deployments can also be started from the platform's Deployment tab.
<!-- sdlc:auto:end how-it-deploys -->

<!-- sdlc:auto:start environments -->
| Name | Service | Runtime | Scaling | Environment |
|---|---|---|---|---|
| Svelte Static Hosting | S3 + CloudFront (static SPA origin) | Static assets | CDN edge, no servers | dev |
| Flask API Service | AWS App Runner (Flask 3.0 under gunicorn) | Python 3.12 container | Single small instance, scale-to-few | dev |
| PostgreSQL Database | Amazon RDS for PostgreSQL 16 | PostgreSQL 16 | Single small instance with automated backups | dev |
<!-- sdlc:auto:end environments -->

<!-- sdlc:auto:start live -->
**Frontend URL:** https://pde74db62fcf6.dshared.amplifyapp.local

**Backend URL:** https://de74db62fcf6.local.awsapprunner.local

**Database:** PostgreSQL · aisdlc_de74db62fcf6

**Version:** 650ec3d8bea8

**Commit:** `650ec3d`

**Finished:** 2026-12-12
<!-- sdlc:auto:end live -->

<!-- sdlc:auto:start topology -->
```mermaid
graph LR
  n_Svelte_Static_Hosting["Svelte Static Hosting<br/>S3 + CloudFront (static SPA origin)"]
  n_Flask_API_Service["Flask API Service<br/>AWS App Runner (Flask 3.0 under gunicorn)"]
  n_PostgreSQL_Database["PostgreSQL Database<br/>Amazon RDS for PostgreSQL 16"]
  n_Svelte_Static_Hosting -->|"HTTPS"| n_Flask_API_Service
  n_Flask_API_Service -->|"TLS (PostgreSQL wire protocol)"| n_PostgreSQL_Database
```
<!-- sdlc:auto:end topology -->
