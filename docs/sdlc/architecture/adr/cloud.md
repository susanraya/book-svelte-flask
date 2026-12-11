<!-- sdlc:auto:start adr -->
# ADR-0004: Use AWS for Cloud

Status: Accepted  
Date: 2026-12-11

## Context and Problem Statement

Which Cloud technology does the project use? Decided in architecture v1.

## Considered Options

- AWS
- Fly.io
- Render

## Decision Outcome

Chosen option: AWS, because The approved cloud. Managed RDS PostgreSQL removes manual patching and backups, static hosting via S3/CloudFront serves the Svelte SPA, and App Runner runs the Flask API. Scales down to low cost for personal use.

## Consequences

More configuration surface than an all-in-one PaaS, but the managed services keep day-to-day operations minimal.
<!-- sdlc:auto:end adr -->