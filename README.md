# EuroSA Bank — Granular Microservices (POC)

Intentionally **over-decomposed** Java/Spring Boot estate for the AI-driven migration framework POC.

## Structure

- `landscape-manifest.yaml` — 16 granular services, smells, target bounded contexts
- `discovery-pack.yaml` — synthetic data organized across business, application, code, data, integration, NFR, security, and operational discovery
- `docs/generated/` — generated documentation categorized into `business/`, `technical-design/`, and `sre/` folders
- `granular-services/` — Generated Spring Boot modules (one per granular service)
- `../metadata/` — Synthetic traces, co-change, teams, capabilities

## Discovery data

`discovery-pack.yaml` provides a structured discovery view of the sample landscape and points back to `landscape-manifest.yaml` for service ownership, ports, dependencies, databases, and tables. NFR targets and security controls are illustrative exercise assumptions; the generated service stubs do not implement or verify them. All data is synthetic.

Generate or refresh the documentation after changing the manifest or discovery pack:

```bash
python scripts/generate_discovery_docs.py
```

The script writes `docs/generated/business/business-overview.md`, `docs/generated/technical-design/technical-design.md` (system architecture and design), and `docs/generated/sre/sre-operations.md`. The system design contains logical and local physical architecture diagrams; the business overview contains the layered business architecture image. It requires PyYAML and Pillow (`pip install pyyaml pillow`).

## Attribution

Granular landscape intentionally degraded with:

- Shared databases across split services
- Synchronous REST chains
- Granularity and false-cohesion smells

## Run a service locally

```bash
cd granular-services/customer-identity-service
mvn spring-boot:run
```

Requires MySQL on localhost:3306 (see root `docker-compose.yml`).

## Regenerate services

```bash
python ../scripts/generate_granular_services.py
```
