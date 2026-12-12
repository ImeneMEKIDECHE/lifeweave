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

The baseline note, relationships, dates, map coordinates and short map labels are curated. Results are computed on ingestion and saved for reload. The default public demo has no free-text extraction. See the optional local extension below. Do not feed real personal information to this fictional demo.

## Persistence and isolation

A successful weave atomically publishes a separate Relate file under `.atlas-data/` or ATLAS_DATA. A random HTTP-only cookie selects it. Different profiles have independent files. Tabs with the same host and browser profile share the cookie, even across ports. Refresh other tabs after a reset. Replay deletes only the selected session. Clearing cookies loses access. Cookies last 24 hours. Old files are removed on subsequent store requests based on modification time. A maximum of 1,000 session files is enforced. Keep a dedicated writable directory for this release. The original prototype’s atlas.rl is unused.

Graph access is serialized in one process. This supports a small demo audience. There is no login, high-availability setup, migration service or built-in traffic throttling. Use a single replica, persistent disk and host-level request limits. Ephemeral storage loses session progress on replacement. The seed remains available in the release.

## Public hosting

[Try the deployed atlas](https://lifeweave-atlas.onrender.com/). Render built the Dockerfile from commit `487780c` on the public `hackathon` branch. The verified service uses one free instance, no API key and the /health path. The image includes the seed. Per-session working copies live on [ephemeral storage](https://render.com/docs/free) and disappear on sleep, restart or redeploy. The service may need about one minute to start after 15 minutes of inactivity. Open the demo before recording.

### Hosting with durable session storage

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

For local HTTP-only container testing add `-e ATLAS_SECURE=0` before the image name. Keep secure cookies enabled on public HTTPS. The Dockerfile checks the seed at build time. The hosted Docker build and HTTPS walkthrough were verified on Render. Linux x86-64 wheel availability was checked separately.

Before publishing the URL, repeat the walkthrough over HTTPS, open a second browser profile to check the untouched starting state, restart the service with its disk attached, and confirm the first profile still sees its discovery. Confirm replay leaves the second session intact. A successful health response alone does not validate the UI.

## Verification and integration

`tests/test_atlas.py` checks the fixture against the fictional records, validates each path and its provenance, deletes a barrier, changes a source title, introduces another shared blocker and resolves the original one in disposable copies. HTTP tests use temporary directories, independent cookie jars, six concurrent clients, expiry, repeated weave, replay, server restart and protected file checks. `tests/test_impact.py` exercises the shared impact engine including negative controls.

The release includes the backend connection-lifecycle changes and their three callers from the local hackathon worktree. The legacy synthetic databases remain for Streamlit compatibility. Only fixtures/nora-atlas.rl is included in the Docker image. Runtime stores, credentials, local environments and private memory are excluded.

## Optional local Claude intake

The public release runs the complete credential-free Nora demonstration. An optional extension supports one additional free-text journal entry after the December discovery in each replay. It requires an Anthropic account with model access and may incur charges. Use fictional material. The preview sends the entry and Nora’s fictional context to Anthropic. Keep this mode on a trusted personal machine. Never proxy, tunnel or expose the live server.

In the same virtual environment, configure ANTHROPIC_API_KEY in the server environment using a secret manager. Do not put the value in Git, a URL or the browser.

```sh
.venv/bin/python -m pip install -r requirements-live.txt
ATLAS_LIVE=1 ATLAS_HOST=127.0.0.1 PORT=8506 ATLAS_DATA=.atlas-live .venv/bin/python atlas.py
```

Open [local intake](http://127.0.0.1:8506/). Weave the curated note, close the changes panel, then select **Weave something new**. Enter up to 2,500 characters. Preview the proposed atoms and relationships. Check whether each linked active obstacle is actually removed. An unchecked resolution is saved as RELATED_TO. Confirm once to write to a temporary copy and publish it to the same session. Open **New threads** for the effects. Replay deletes that session’s added knowledge. Use a separate browser profile or hostname when comparing two ports because cookies are host-scoped.

The extension validates the key against the models endpoint on startup. A missing SDK, missing or rejected key, or unavailable endpoint leaves the standard demo running. Model access, credit or network errors during preview can still prevent extraction. Restart after correcting credentials. The public Docker image omits the extension, SDK and its configuration. The default application registers neither paid endpoint.

The optional flow uses llm_research.extract_katoms with graph context. Output is probabilistic. Review it for errors before saving. Validation limits a proposal to four new atoms and six outgoing links, matches normalized names or existing IDs, rejects invalid endpoints/types and uses server-generated IDs. It does not merge semantic aliases reliably. Duplicate-only notes and malformed proposals can be rejected. Drafts are held in memory and valid for five minutes. Confirmed text is stored in the dedicated local session file subject to the same replay and expiry rules. Use no sensitive information.

The additional analysis uses impact_engine.analyze_impact up to two hops and accepts direct ENABLES, direct CONTRADICTS and ENABLES followed by BLOCKS. Other connections may be visible without generating an impact. An additional journal entry may change a previous assessment. Graph evidence preserves the original December results separately. The live extension is a bounded demonstration, not a general-purpose document importer. Automated live contract tests use synthetic proposals. Real Claude access is optional and is never invoked by the test suite.
