# LifeWeave · Nora’s atlas

Start at the repository root with CPython 3.14 and pip. Verified on macOS ARM64 with Python 3.14.2. These commands use a POSIX shell. Installation needs access to PyPI. The demo and tests run offline with loopback networking.

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements-atlas.txt
.venv/bin/python -m pip check
.venv/bin/python -m unittest discover
.venv/bin/python atlas.py
```

Open [Nora’s atlas](http://127.0.0.1:8504/) in a desktop browser. Keep cookies enabled and use the same hostname throughout. If 8504 is occupied, run `PORT=8505 .venv/bin/python atlas.py` and use that port. No external graph service, API keys, Streamlit or LLM packages are required.

## A short walkthrough

1. Select the Elderly Services Navigator bloom. Read Nora’s March 2022 journal and follow the obstacles. Close the panel.
2. Open the latest note and select **Weave into the atlas**. The pre-mapped December 2026 entry adds two resources. The highlighted paths follow the analysis.
3. Select Multilingual Voice Navigation. The voice barrier has been addressed in the model. The two larger projects still have active obstacles.
4. Choose **Explore all changes** and preview lifting the four-hour limit. The coordination hub has no other recorded blocker. The navigator still needs a formal partner. A contact alone does not establish a partnership.
5. Open **Graph evidence** to inspect saved impact paths, directed edges, source-backed atoms and preview inputs/outputs. Refresh to reload the stored analysis. Select **What became possible?** and **Replay from before the note** to reset this session.

## What runs

The shipped binary `fixtures/nora-atlas.rl` contains 13 KAtoms, five fictional sources and 14 atom-to-atom relationships, plus MENTIONS links. It was generated from scratch with `demo_nora.py` and two RELATED_TO links grounded in the March 2022 journal. To intentionally rebuild the fixture run `.venv/bin/python -c 'import atlas; atlas.build_seed()'` and rerun the tests. Binary bytes can vary. Normal startup only opens copies.

`atlas.py` serves the SVG interface and five routes. GET / serves the page. GET /graph reads the graph. POST /weave and /reset require the X-Atlas header with value 1. GET /health checks a fresh copy and writable storage. There is no general file server or user-supplied query endpoint.

On ingestion, `demo_nora.ingest_new_discovery` writes two atoms, their source and three typed edges. `relate_graph.find_impact_paths` executes a bounded Cypher traversal in Relate.

```cypher
MATCH p=(a:KAtom {id: $id})-[*1..3]->(b:KAtom)
RETURN nodes(p) AS ns, relationships(p) AS rs
```

`impact_engine.analyze_impact` classifies the paths and checks other incoming BLOCKS edges. The scenario produces three feasibility assessments, two resolved constraints and one challenged assumption. ENABLES directed at an obstacle means the resource addresses it. The engine writes resolved and feasible statuses. Partial feasibility and challenged beliefs are assessments stored on AtlasEvent. Their underlying records retain the original status. The panel separates this assessment from the earlier record. Edge descriptions preserve their source wording.

`atlas.previews` groups active BLOCKS edges by the affected ambitions and excludes one shared blocker at a time in memory. This is a set difference over Relate results. It does not update the database, infer available hours, rank actions or model new cascading effects. No recorded blockers is a statement about graph coverage only.

The note, relationships, dates, map coordinates and short map labels are curated. Results are computed on ingestion and saved for reload. There is no arbitrary text extraction in this atlas. The legacy extraction path in llm_research.py requires an external model and separate credentials. Do not feed real personal information to this fictional demo.

## Persistence and isolation

A successful weave atomically publishes a separate Relate file under `.atlas-data/` or ATLAS_DATA. A random HTTP-only cookie selects it. Different profiles have independent files. Tabs with the same host and browser profile share the cookie, even across ports. Refresh other tabs after a reset. Replay deletes only the selected session. Clearing cookies loses access. Cookies last 24 hours. Old files are removed on subsequent store requests based on modification time. A maximum of 1,000 session files is enforced. Keep a dedicated writable directory for this release. The original prototype’s atlas.rl is unused.

Graph access is serialized in one process. This supports a small demo audience. There is no login, high-availability setup, migration service or built-in traffic throttling. Use a single replica, persistent disk and host-level request limits. Ephemeral storage loses session progress on replacement. The seed remains available in the release.

## Public hosting after approval

The simplest option is a single Python web service with CPython 3.14, managed HTTPS and a writable persistent disk mounted at /data. Set ATLAS_DATA=/data, ATLAS_SECURE=1 and ATLAS_HOST=0.0.0.0. Use the host’s PORT or 8504. Set the health path to /health. Disable automatic scaling. Use a dedicated hostname and serve at the domain root. No app secrets are needed.

Build command

```sh
python -m pip install --only-binary=:all: -r requirements-atlas.txt && python -m pip check
```

Start command

```sh
python atlas.py
```

For a Docker host with a local HTTPS reverse proxy, use the allowlisted Docker build context and a named volume. The container runs as UID 10001, which must be able to write /data. Forward the public HTTPS origin to the host’s loopback port 8505.

```sh
docker build --platform linux/amd64 -t lifeweave-atlas .
docker run -d --name lifeweave-atlas --restart unless-stopped -p 127.0.0.1:8505:8504 -v lifeweave-data:/data lifeweave-atlas
curl -fsS http://127.0.0.1:8505/health
```

For local HTTP-only container testing add `-e ATLAS_SECURE=0` before the image name. Keep secure cookies enabled on public HTTPS. The Dockerfile checks the seed at build time. The image has not been built on the development Mac. Linux x86-64 wheel availability was checked separately.

Before publishing the URL, repeat the walkthrough over HTTPS, open a second browser profile to check the untouched starting state, restart the service with its disk attached, and confirm the first profile still sees its discovery. Confirm replay leaves the second session intact. A successful health response alone does not validate the UI.

## Verification and integration

`tests/test_atlas.py` checks the fixture against the fictional records, validates each path and its provenance, deletes a barrier, changes a source title, introduces another shared blocker and resolves the original one in disposable copies. HTTP tests use temporary directories, independent cookie jars, six concurrent clients, expiry, repeated weave, replay, server restart and protected file checks. `tests/test_impact.py` exercises the shared impact engine including negative controls.

The atlas branch includes the backend connection-lifecycle changes and their three callers from the local hackathon worktree. Compare the four files again before integration if that worktree advances. Never replace the original worktree or stage its live database. The legacy synthetic databases remain for Streamlit compatibility. Only fixtures/nora-atlas.rl is included in the Docker image. Runtime stores, credentials, local environments and private memory are excluded.
