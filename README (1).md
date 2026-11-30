# SmartRegion Logistics V3

**SmartRegion Sachsen-Anhalt | AAS-based logistics collaboration and partner matching**

[![Live demo](https://img.shields.io/badge/Live_demo-Streamlit-FF4B4B)](https://smartregion-logistics-v3.streamlit.app)
[![License](https://img.shields.io/badge/License-MIT-blue)](LICENSE)

SmartRegion Logistics V3 is a research and demonstration prototype for discovering and sharing logistics resources across companies. It uses the Asset Administration Shell (AAS) to represent company profiles, capabilities, resource fleets, live logistics requirements and matching results. The application supports companies acting as both resource providers and requesters.

**Live application:** https://smartregion-logistics-v3.streamlit.app

## Features

- Company-centric AAS representation of trucks, warehouses and forklifts.
- Resource discovery and company network overview.
- Resource creation, reading, editing and deletion through the application.
- Live requirement updates and persisted matching results.
- Rule-based resource qualification with matching and rejection explanations.
- Geographic ranking using estimated pickup distances and excess capacity.
- Route distance, duration and map visualization.
- English and German user interface.
- Persistent MongoDB storage and API-key-protected cloud backend.

## System architecture

```mermaid
flowchart TD
    U[Project partners / demo users] -->|HTTPS| S[Streamlit Community Cloud]
    S -->|HTTPS + X-API-Key| C[Caddy reverse proxy on Render :8081]
    C -->|Loopback HTTP| B[Eclipse BaSyx :8082]
    B -->|MongoDB connection| M[(MongoDB Atlas)]
    S -->|Geocoding| N[OpenStreetMap Nominatim]
    S -->|Driving route estimates| O[OSRM]
    G[GitHub repository] -. deployment .-> S
    G -. deployment .-> C
```

| Layer | Technology | Responsibility |
| --- | --- | --- |
| Frontend | Python, Streamlit | Dashboard, requirements, matching and resource management |
| AAS backend | Eclipse BaSyx 2.0 snapshot | AAS and submodel REST repositories |
| API gateway | Caddy | API-key validation and reverse proxy |
| Database | MongoDB / MongoDB Atlas | Persistent AAS and submodel storage |
| Routing | Nominatim, OSRM | Geocoding and estimated driving routes |
| Deployment | Docker, Render, Streamlit Community Cloud | Containerized backend and hosted frontend |
| Source control | GitHub | Application code, models and deployment configuration |

## AAS information model

Each company owns an AAS referencing three submodels. Individual resources are represented as collections within its ResourceFleet submodel rather than as separate company-independent shells.

```mermaid
flowchart LR
    C[Company AAS] --> P[SmartRegionCompanyProfile]
    C --> K[SmartRegionProvidedCapabilities]
    C --> F[SmartRegionResourceFleet]
    F --> T[Trucks / warehouses / forklifts]
    D[DynamicDemand_AAS] --> R[SmartRegionRequirement]
    M[MatchingResult_AAS] --> S[SmartRegionMatchingResult]
    R -. matching input .-> S
    F -. resource input .-> S
```

| Custom submodel template | Purpose |
| --- | --- |
| `SmartRegionCompanyProfile` | Company identity and participation information |
| `SmartRegionProvidedCapabilities` | Offered logistics capabilities |
| `SmartRegionResourceFleet` | Company-owned resources and their properties |
| `SmartRegionRequirement` | Current demand, requesting company and required constraints |
| `SmartRegionMatchingResult` | Latest ranked matches and matching explanations |

These five templates are project-specific SmartRegion SMTs, not official IDTA templates.

### Demonstration dataset

| Company | Resources |
| --- | --- |
| ElbeLogistik GmbH | 2 trucks, 1 warehouse |
| SaaleTrans GmbH | 2 trucks |
| HarzWare Logistics GmbH | 2 warehouses, 1 forklift |
| SmartParts Manufacturing GmbH | 1 truck, 1 warehouse |

The initial seed contains **4 companies, 10 resources, 6 AAS and 14 submodels**. Two additional shells hold the shared dynamic demand and matching result. Counts in the live application can change as users edit resources.

## Matching methodology

1. Read the current requirement, company profiles and resource fleets from BaSyx.
2. Exclude resources belonging to the requesting company.
3. Apply hard constraints: resource type, capacity unit, sufficient capacity, emission class (unless unrestricted), required temperature control, operational status and availability status.
4. For qualifying resources, estimate the pickup journey from current resource location to requirement origin. Identical textual locations are treated as zero pickup distance.
5. Rank by ascending pickup distance, then ascending excess capacity. Unknown pickup distances are ranked after known distances; routing failure does not reject an otherwise qualifying resource.
6. Persist the latest matching result and accepted-resource explanations in `SmartRegionMatchingResult`; rejected-resource explanations are returned by the evaluation for display.

The pickup journey is distinct from the requested origin-to-destination route. The current matching algorithm checks availability status, **not overlap of requested and offered time windows**. Routing is Germany-focused and uses general driving estimates, not truck-specific restrictions or real-time fleet tracking.

## Repository structure

```text
SmartRegion_Logistics_V3/
├── AAS/                         # AASX packages, custom SMTs and model documentation
│   ├── README.md
│   └── repository_seed/
│       └── SmartRegion_Repository_Seed.json
├── app/
│   ├── streamlit_app.py          # Main application
│   └── services/                # BaSyx, requirement, matching, resource,
│                                # routing, translation and UI services
├── basyx/
│   ├── application.properties   # Local BaSyx configuration
│   ├── application-cloud.properties
│   ├── Caddyfile
│   ├── Dockerfile
│   └── start-cloud.sh
├── scripts/
│   └── seed_repository.py        # Cloud seed import utility
├── docker-compose.yml
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

See [AAS model documentation](AAS/README.md) for further model notes.

## Local installation

Prerequisites: Git, Docker with Compose, and Python (original development environment: 3.14.8).

```bash
git clone https://github.com/Akhilesh290301/SmartRegion_Logistics_V3.git
cd SmartRegion_Logistics_V3
docker compose up -d
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate the environment using `.venv\Scripts\activate` in Command Prompt or the appropriate PowerShell activation script.

Local endpoints:

| Service | Address |
| --- | --- |
| BaSyx REST API | http://localhost:8181 |
| BaSyx GUI | http://localhost:3100 |
| Streamlit (after startup) | http://localhost:8501 |

Check that BaSyx is ready:

```bash
curl --fail http://localhost:8181/shells
```

### Initialize an empty local repository

The supplied cloud seed script targets the hosted backend; do not run it to initialize a local database. For a fresh local repository, use the following local-only import from the repository root. It refuses to seed a nonempty repository and imports submodels before shells.

```bash
python - <<'PY'
import json
from pathlib import Path
import requests

base = 'http://localhost:8181'
data = json.loads(Path('AAS/repository_seed/SmartRegion_Repository_Seed.json').read_text())
for endpoint in ('shells', 'submodels'):
    r = requests.get(f'{base}/{endpoint}', timeout=30)
    r.raise_for_status()
    if r.json()['result']:
        raise SystemExit('Repository is not empty; refusing to seed.')
for endpoint, key in [('submodels', 'submodels'), ('shells', 'assetAdministrationShells')]:
    for item in data[key]:
        r = requests.post(f'{base}/{endpoint}', json=item, timeout=60)
        r.raise_for_status()
        print(endpoint, item['idShort'], r.status_code)
PY
```

If the import stops partway through, inspect existing objects before continuing; do not delete the database blindly. The seed represents initial demo data, not a backup of live edits.

Start the application:

```bash
export BASYX_URL=http://localhost:8181
unset BASYX_API_KEY
streamlit run app/streamlit_app.py
```

To stop local services, use `docker compose down`. Do not use `docker compose down -v` unless intentionally deleting local persisted data.

## Cloud deployment

### Backend: Render and MongoDB Atlas

Create a Docker web service using this repository, branch `main`, root directory `basyx`, and the Dockerfile in that directory. Configure a MongoDB Atlas database named `smartregion_v3`, a restricted database user and network access for the backend.

Set the following environment variables in Render (never commit their secret values):

| Variable | Configuration |
| --- | --- |
| `PORT` | `8081` |
| `BASYX_API_KEY` | Secret random API key |
| `MONGODB_URI` | Atlas connection URI for the dedicated database user |
| `JAVA_TOOL_OPTIONS` | `-Xms64m -Xmx256m` (current demo configuration) |

Caddy binds to the public service port; Java explicitly binds BaSyx to `127.0.0.1:8082`. Render terminates public HTTPS. Check the logs for `Tomcat started on port 8082` and successful AAS environment startup before testing authenticated requests.

Current backend: `https://smartregion-logistics-v3.onrender.com`.

For initial cloud seeding, run the following from the repository root and enter the current API key at the hidden prompt:

```bash
python3 scripts/seed_repository.py
```

The script targets the current cloud deployment, imports submodels before shells and skips existing IDs. For a different deployment, review and change its `BASE` URL first. Only authorized operators should seed the database.

### Frontend: Streamlit Community Cloud

| Setting | Value |
| --- | --- |
| Repository | `Akhilesh290301/SmartRegion_Logistics_V3` |
| Branch | `main` |
| Main file | `app/streamlit_app.py` |
| Dependencies | `requirements.txt` |

Use a Python version compatible with the pinned dependencies. In Streamlit Cloud's Secrets settings, configure the following top-level keys:

```toml
BASYX_URL = "https://smartregion-logistics-v3.onrender.com"
BASYX_API_KEY = "<your-secret-api-key>"
```

Do not add the MongoDB URI to Streamlit: the frontend communicates with BaSyx through Caddy, not directly with MongoDB.

## REST API and security

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/shells` | List AAS shells |
| GET | `/submodels` | List submodels |
| GET | `/submodels/{encodedId}` | Read a submodel |
| PUT | `/submodels/{encodedId}` | Update an existing submodel |
| POST | `/submodels` | Import a submodel |
| POST | `/shells` | Import a shell |

Individual identifiers use URL-safe Base64 without padding. Resource CRUD and requirement/result updates are implemented as updates to their containing submodels.

Cloud API requests require the `X-API-Key` header. Caddy validates the header and removes it before forwarding the request to BaSyx. Keep the key and MongoDB credentials in hosting secrets; rotate exposed credentials. The local Compose setup is intended for trusted development only, with published API and GUI ports bound to loopback.

## Deployment verification

Verified during the November 2026 deployment:

- Missing/invalid API key rejected with HTTP 401.
- Authenticated shell and submodel reads returned HTTP 200.
- All 6 shells and 14 submodels were imported with HTTP 201.
- All 20 imported objects were found on the subsequent persistence check, without reimporting them.
- Hosted Streamlit dashboard connected successfully and displayed the initial dataset.
- Creation and display of a temporary test resource were observed in the hosted frontend.

This is a deployment smoke-test record, not a comprehensive automated test suite or security audit. Test resource cleanup and full regression testing should be confirmed before handover.

## Known limitations and future work

- Public shared demo: no individual user authentication or company-level authorization; users with frontend access may modify shared data.
- A single live requirement and matching-result submodel are shared across sessions; concurrent writes can overwrite one another. Resource updates replace whole submodels and do not use optimistic locking.
- Company registration and profile management are not provided as a complete verified self-service workflow.
- Availability-window overlap and stronger input validation remain to be implemented.
- Public routing/geocoding services have usage limits; caching, throttling and a production routing provider are recommended. Do not send sensitive addresses without authorization.
- Free hosting may sleep or return temporary HTTP 502 during startup. The extended client timeout helps with slow responses but does not automatically resolve a gateway error; readiness checks and bounded read retries are future improvements.
- AASX packages lack OPC origin/relationship entries required by direct BaSyx AASX import. Use the JSON seed; validate and repair packages before production use.
- Snapshot/latest container tags and pinned dependencies require compatibility review and reproducible versioning before production rollout.
- Production rollout requires access controls, backup/restore validation, monitoring, concurrent-user testing and approval for processing real partner data.

## License

See [LICENSE](LICENSE). Confirm project-owner approval before distributing partner-specific artifacts or data.
