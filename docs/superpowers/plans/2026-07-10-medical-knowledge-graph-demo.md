# Medical Knowledge Graph Demo Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local, presentation-ready medical knowledge graph web app that combines guided graph exploration with evidence-linked natural-language Q&A.

**Architecture:** Keep the existing classifier/parser/searcher as a compatibility core behind a new FastAPI adapter. Expose stable read-only JSON contracts to a Vue 3 SPA, render bounded graph slices with Cytoscape.js, and use structured evidence paths to synchronize answers with graph highlighting.

**Tech Stack:** Python 3.12, FastAPI, Pydantic, py2neo, Neo4j 4.4, pytest, Vue 3, TypeScript, Vite, Cytoscape.js, Vitest, Vue Test Utils, Playwright.

**Source Spec:** `docs/superpowers/specs/2026-07-10-medical-knowledge-graph-demo-design.md`

**Commit Rule:** The repository `AGENTS.md` forbids automatic commits. Each commit step below is a logical checkpoint and may run only after the user explicitly authorizes commits.

---

## Planned File Structure

```text
backend/
  __init__.py
  app/
    __init__.py
    main.py                 # FastAPI application and lifespan
    config.py               # Environment-backed settings
    dependencies.py         # Singleton service dependencies
    api/
      __init__.py
      health.py             # GET /api/health
      entities.py           # GET /api/entities/search
      graph.py              # GET /api/graph/{entity_id}
      qa.py                 # POST /api/qa
      examples.py           # GET /api/examples
    models/
      __init__.py
      common.py             # Entity and error models
      graph.py              # Graph node, edge, response models
      qa.py                 # Question and answer models
    services/
      __init__.py
      graph_service.py      # Read-only Neo4j graph queries
      qa_service.py         # Legacy pipeline orchestration
      response_mapper.py    # Legacy result to API contract
      health_service.py     # Dependency health checks
      examples.py           # Curated demo examples
  tests/
    conftest.py
    test_config.py
    test_health_api.py
    test_entity_search_api.py
    test_graph_api.py
    test_qa_api.py
    test_response_mapper.py
frontend/
  package.json
  vite.config.ts
  tsconfig*.json
  index.html
  src/
    main.ts
    App.vue
    styles.css
    api/client.ts
    types/api.ts
    constants/graphStyle.ts
    composables/useMedicalGraph.ts
    components/AppHeader.vue
    components/SystemStatus.vue
    components/EntitySearch.vue
    components/GraphCanvas.vue
    components/GraphToolbar.vue
    components/GraphLegend.vue
    components/RelationFilters.vue
    components/QuestionComposer.vue
    components/AnswerDrawer.vue
    components/EmptyState.vue
  tests/
    setup.ts
    api-client.test.ts
    useMedicalGraph.test.ts
    GraphCanvas.test.ts
    QuestionComposer.test.ts
    AnswerDrawer.test.ts
  e2e/demo.spec.ts
  playwright.config.ts
.env.example
requirements.txt
requirements-dev.txt
docker-compose.yml
README.md
question_classifier.py
question_parser.py
answer_search.py
tests/
  test_question_parser.py
  test_answer_search.py
  test_runtime_compatibility.py
```

---

### Task 1: Lock Down Legacy Q&A Behavior and Resource Handling

**Files:**
- Modify: `question_classifier.py`
- Create: `tests/test_question_classifier.py`
- Modify: `tests/test_runtime_compatibility.py`

- [ ] **Step 1: Write failing tests for UTF-8 word loading and closed files**

Add to `tests/test_question_classifier.py`:

```python
import tempfile
import unittest
import warnings
from pathlib import Path

from question_classifier import QuestionClassifier


class QuestionClassifierTests(unittest.TestCase):
    def test_load_words_reads_utf8_and_ignores_blank_lines(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "words.txt"
            path.write_text("糖尿病\n\n高血压\n", encoding="utf-8")

            self.assertEqual(
                QuestionClassifier.load_words(path),
                ["糖尿病", "高血压"],
            )

    def test_initialization_does_not_leak_open_files(self):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ResourceWarning)
            QuestionClassifier()

        self.assertEqual(
            [warning for warning in caught if warning.category is ResourceWarning],
            [],
        )
```

- [ ] **Step 2: Run tests and confirm the resource test fails**

Run:

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_question_classifier -v
```

Expected: `test_initialization_does_not_leak_open_files` fails or emits captured `ResourceWarning` entries because the current list comprehensions do not close files.

- [ ] **Step 3: Add one reusable UTF-8 loader and replace direct opens**

In `question_classifier.py`, add this method to `QuestionClassifier` and use it for all eight word lists:

```python
    @staticmethod
    def load_words(path):
        with open(path, encoding="utf-8") as word_file:
            return [line.strip() for line in word_file if line.strip()]
```

Initialization must use:

```python
        self.disease_wds = self.load_words(self.disease_path)
        self.department_wds = self.load_words(self.department_path)
        self.check_wds = self.load_words(self.check_path)
        self.drug_wds = self.load_words(self.drug_path)
        self.food_wds = self.load_words(self.food_path)
        self.producer_wds = self.load_words(self.producer_path)
        self.symptom_wds = self.load_words(self.symptom_path)
        self.deny_words = self.load_words(self.deny_path)
```

- [ ] **Step 4: Run focused and compatibility tests**

Run:

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_question_classifier tests.test_runtime_compatibility -v
```

Expected: all tests pass with no `ResourceWarning` output.

- [ ] **Step 5: Review diff and optional commit checkpoint**

Run:

```powershell
git diff --check
git diff -- question_classifier.py tests/test_question_classifier.py tests/test_runtime_compatibility.py
```

If the user has authorized commits:

```powershell
git add question_classifier.py tests/test_question_classifier.py tests/test_runtime_compatibility.py
git commit -m "fix: close medical dictionary files"
```

---

### Task 2: Parameterize Legacy Cypher and Preserve Structured Results

**Files:**
- Modify: `question_parser.py`
- Modify: `answer_search.py`
- Create: `tests/test_question_parser.py`
- Create: `tests/test_answer_search.py`

- [ ] **Step 1: Write failing parser tests for parameterized query objects**

Create `tests/test_question_parser.py`:

```python
import unittest

from question_parser import QuestionPaser


class QuestionParserTests(unittest.TestCase):
    def setUp(self):
        self.parser = QuestionPaser()

    def test_disease_symptom_uses_parameters(self):
        result = self.parser.sql_transfer("disease_symptom", ["糖尿病"])

        self.assertEqual(len(result), 1)
        self.assertIn("m.name = $entity", result[0]["cypher"])
        self.assertNotIn("糖尿病", result[0]["cypher"])
        self.assertEqual(result[0]["parameters"], {"entity": "糖尿病"})

    def test_unknown_question_type_returns_empty_list(self):
        self.assertEqual(self.parser.sql_transfer("unknown", ["糖尿病"]), [])
```

- [ ] **Step 2: Write failing searcher tests for query parameters and raw records**

Create `tests/test_answer_search.py`:

```python
import unittest

from answer_search import AnswerSearcher


class FakeCursor:
    def data(self):
        return [{"m.name": "糖尿病", "n.name": "多饮", "r.name": "疾病症状"}]


class FakeGraph:
    def __init__(self):
        self.calls = []

    def run(self, cypher, parameters=None):
        self.calls.append((cypher, parameters))
        return FakeCursor()


class AnswerSearcherTests(unittest.TestCase):
    def test_search_main_executes_parameters_and_returns_structured_records(self):
        graph = FakeGraph()
        searcher = AnswerSearcher(graph=graph)
        sqls = [{
            "question_type": "disease_symptom",
            "sql": [{
                "cypher": "MATCH (m:Disease)-[r:has_symptom]->(n:Symptom) WHERE m.name = $entity RETURN m.name, r.name, n.name",
                "parameters": {"entity": "糖尿病"},
            }],
        }]

        result = searcher.search_main(sqls)

        self.assertEqual(graph.calls[0][1], {"entity": "糖尿病"})
        self.assertEqual(result[0]["question_type"], "disease_symptom")
        self.assertEqual(result[0]["records"][0]["n.name"], "多饮")
        self.assertIn("糖尿病", result[0]["answer"])
```

- [ ] **Step 3: Run tests and confirm current string queries fail**

Run:

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_question_parser tests.test_answer_search -v
```

Expected: failures because `sql_transfer` currently returns strings and `AnswerSearcher` does not accept an injected graph or return records.

- [ ] **Step 4: Change parser output to parameterized query objects**

Every branch in `QuestionPaser.sql_transfer` must return this shape:

```python
{
    "cypher": "MATCH (...) WHERE m.name = $entity RETURN ...",
    "parameters": {"entity": entity},
}
```

Use a helper inside `sql_transfer` to prevent duplicated object construction:

```python
        def query(cypher, entity):
            return {"cypher": cypher, "parameters": {"entity": entity}}
```

Do not allow entity values to be formatted into the Cypher string. Relationship and label names remain fixed literals selected by known `question_type` branches.

- [ ] **Step 5: Inject Graph and return structured search groups**

Update `AnswerSearcher`:

```python
class AnswerSearcher:
    def __init__(self, graph=None):
        self.g = graph or Graph(
            os.getenv("NEO4J_URI", "http://127.0.0.1:7474"),
            auth=(
                os.getenv("NEO4J_USER", "neo4j"),
                os.getenv("NEO4J_PASSWORD", ""),
            ),
        )
        self.num_limit = 20

    def search_main(self, sqls):
        groups = []
        for sql_group in sqls:
            records = []
            for query in sql_group["sql"]:
                records.extend(
                    self.g.run(
                        query["cypher"],
                        parameters=query["parameters"],
                    ).data()
                )
            answer = self.answer_prettify(sql_group["question_type"], records)
            if answer:
                groups.append({
                    "question_type": sql_group["question_type"],
                    "answer": answer,
                    "records": records,
                })
        return groups
```

Import `os`. Update `ChatBotGraph.chat_main` later in Task 5 through `QAService`; do not add a temporary compatibility branch here.

- [ ] **Step 6: Run parser, searcher, and full legacy tests**

Run:

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_question_parser tests.test_answer_search -v
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Expected: all tests pass and parser tests prove entity values are absent from Cypher strings.

- [ ] **Step 7: Review and optional commit checkpoint**

```powershell
git diff --check
git diff -- question_parser.py answer_search.py tests/test_question_parser.py tests/test_answer_search.py
```

If authorized:

```powershell
git add question_parser.py answer_search.py tests/test_question_parser.py tests/test_answer_search.py
git commit -m "fix: parameterize medical graph queries"
```

---

### Task 3: Add FastAPI Configuration, Models, and Health Endpoint

**Files:**
- Modify: `requirements.txt`
- Create: `requirements-dev.txt`
- Create: `.env.example`
- Create: `backend/app/__init__.py`
- Create: `backend/app/config.py`
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/common.py`
- Create: `backend/app/models/graph.py`
- Create: `backend/app/models/qa.py`
- Create: `backend/app/services/__init__.py`
- Create: `backend/app/services/health_service.py`
- Create: `backend/app/dependencies.py`
- Create: `backend/app/api/__init__.py`
- Create: `backend/app/api/health.py`
- Create: `backend/app/main.py`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_config.py`
- Create: `backend/tests/test_health_api.py`

- [ ] **Step 1: Add dependency pins**

Append to `requirements.txt`:

```text
fastapi>=0.115,<1
uvicorn[standard]>=0.34,<1
```

Create `requirements-dev.txt`:

```text
-r requirements.txt
httpx>=0.28,<1
pytest>=8.3,<9
pytest-cov>=6,<7
```

Create `.env.example`:

```dotenv
NEO4J_URI=http://127.0.0.1:7474
NEO4J_USER=neo4j
NEO4J_PASSWORD=replace-with-local-password
API_HOST=127.0.0.1
API_PORT=8000
FRONTEND_ORIGIN=http://127.0.0.1:5173
```

- [ ] **Step 2: Install development dependencies**

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Expected: FastAPI, Uvicorn, HTTPX and pytest install successfully without changing Python 3.12.

- [ ] **Step 3: Write failing settings and health tests**

Create `backend/tests/test_config.py`:

```python
from backend.app.config import Settings


def test_settings_read_environment(monkeypatch):
    monkeypatch.setenv("NEO4J_URI", "http://neo4j.test:7474")
    monkeypatch.setenv("NEO4J_USER", "reader")
    monkeypatch.setenv("NEO4J_PASSWORD", "secret")

    settings = Settings.from_env()

    assert settings.neo4j_uri == "http://neo4j.test:7474"
    assert settings.neo4j_user == "reader"
    assert settings.neo4j_password == "secret"
```

Create `backend/tests/test_health_api.py`:

```python
from fastapi.testclient import TestClient

from backend.app.main import create_app


class HealthyService:
    def status(self):
        return {"status": "ok", "neo4j": "connected", "classifier": "ready"}


def test_health_returns_dependency_status():
    app = create_app(health_service=HealthyService())
    response = TestClient(app).get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "neo4j": "connected",
        "classifier": "ready",
    }
```

- [ ] **Step 4: Run tests and confirm missing modules fail**

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_config.py backend/tests/test_health_api.py -q
```

Expected: collection fails because `backend.app` modules do not yet exist.

- [ ] **Step 5: Implement settings and API models**

Create `backend/app/config.py`:

```python
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    frontend_origin: str = "http://127.0.0.1:5173"

    @classmethod
    def from_env(cls):
        return cls(
            neo4j_uri=os.getenv("NEO4J_URI", "http://127.0.0.1:7474"),
            neo4j_user=os.getenv("NEO4J_USER", "neo4j"),
            neo4j_password=os.getenv("NEO4J_PASSWORD", ""),
            api_host=os.getenv("API_HOST", "127.0.0.1"),
            api_port=int(os.getenv("API_PORT", "8000")),
            frontend_origin=os.getenv("FRONTEND_ORIGIN", "http://127.0.0.1:5173"),
        )
```

Create `backend/app/models/common.py`:

```python
from pydantic import BaseModel


class EntityRef(BaseModel):
    id: str
    name: str
    type: str
    typeLabel: str | None = None
```

Create `backend/app/models/graph.py`:

```python
from typing import Any
from pydantic import BaseModel, Field


class GraphNode(BaseModel):
    id: str
    name: str
    type: str
    properties: dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    type: str
    label: str


class GraphData(BaseModel):
    centerId: str | None = None
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    truncated: bool = False
    totalNodes: int = 0
    totalEdges: int = 0
```

Create `backend/app/models/qa.py`:

```python
from pydantic import BaseModel, Field
from .common import EntityRef
from .graph import GraphData


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=200)


class EvidencePath(BaseModel):
    nodeIds: list[str]
    edgeIds: list[str]
    label: str


class QuestionResponse(BaseModel):
    resultStatus: str
    answer: str
    questionType: str | None
    questionTypeLabel: str | None
    entities: list[EntityRef]
    graph: GraphData
    evidencePaths: list[EvidencePath]
    suggestedQuestions: list[str]
```

- [ ] **Step 6: Implement health service and app factory**

`HealthService.status()` must report `degraded` when the password is empty; otherwise it calls `graph.run("RETURN 1 AS ok").data()` and catches connection failures. `create_app()` must accept optional injected services for tests, install CORS for the configured local origin, and register `/api/health`. Add `app = create_app()` at module scope so `uvicorn backend.app.main:app` works.

Use this router in `backend/app/api/health.py`:

```python
from fastapi import APIRouter, Request

router = APIRouter(prefix="/api")


@router.get("/health")
def health(request: Request):
    return request.app.state.health_service.status()
```

- [ ] **Step 7: Run backend tests**

```powershell
$env:NEO4J_PASSWORD='test-password'
.\.venv\Scripts\python.exe -m pytest backend/tests/test_config.py backend/tests/test_health_api.py -q
Remove-Item Env:\NEO4J_PASSWORD
```

Expected: 2 tests pass.

- [ ] **Step 8: Review and optional commit checkpoint**

If authorized:

```powershell
git add requirements.txt requirements-dev.txt .env.example backend/app backend/tests
git commit -m "feat: add medical graph API foundation"
```

---

### Task 4: Implement Entity Search and Bounded Graph APIs

**Files:**
- Create: `backend/app/services/graph_service.py`
- Create: `backend/app/api/entities.py`
- Create: `backend/app/api/graph.py`
- Modify: `backend/app/main.py`
- Create: `backend/tests/test_entity_search_api.py`
- Create: `backend/tests/test_graph_api.py`

- [ ] **Step 1: Write failing API tests with an injected graph service**

Create `backend/tests/test_entity_search_api.py`:

```python
from fastapi.testclient import TestClient
from backend.app.main import create_app


class FakeGraphService:
    def search_entities(self, query, limit):
        assert query == "糖尿"
        assert limit == 10
        return [{"id": "Disease:糖尿病", "name": "糖尿病", "type": "Disease", "typeLabel": "疾病"}]


def test_search_entities_returns_matches():
    app = create_app(graph_service=FakeGraphService())
    response = TestClient(app).get("/api/entities/search", params={"q": "糖尿"})
    assert response.status_code == 200
    assert response.json()["items"][0]["name"] == "糖尿病"
```

Create `backend/tests/test_graph_api.py`:

```python
from fastapi.testclient import TestClient
from backend.app.main import create_app


class FakeGraphService:
    def get_neighborhood(self, entity_id, relation_types, limit):
        assert entity_id == "Disease:糖尿病"
        assert relation_types == ["has_symptom"]
        return {
            "nodes": [{"id": "Disease:糖尿病", "name": "糖尿病", "type": "Disease", "properties": {}}],
            "edges": [],
            "truncated": False,
            "totalNodes": 1,
            "totalEdges": 0,
        }


def test_graph_endpoint_decodes_entity_id_and_filters_relations():
    app = create_app(graph_service=FakeGraphService())
    response = TestClient(app).get(
        "/api/graph/Disease%3A糖尿病",
        params={"relationTypes": "has_symptom"},
    )
    assert response.status_code == 200
    assert response.json()["nodes"][0]["id"] == "Disease:糖尿病"
```

- [ ] **Step 2: Run tests and confirm endpoints are missing**

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_entity_search_api.py backend/tests/test_graph_api.py -q
```

Expected: 404 or app factory argument failures.

- [ ] **Step 3: Implement whitelist-backed graph service**

`GraphService` must define immutable mappings for labels and relations:

```python
ENTITY_LABELS = {
    "Disease": "疾病",
    "Symptom": "症状",
    "Check": "检查",
    "Drug": "药品",
    "Food": "食物",
    "Department": "科室",
    "Producer": "药品生产信息",
}

RELATION_LABELS = {
    "has_symptom": "疾病症状",
    "need_check": "所需检查",
    "common_drug": "常用药品",
    "recommand_drug": "推荐药品",
    "do_eat": "宜吃",
    "no_eat": "忌吃",
    "recommand_eat": "推荐食谱",
    "belongs_to": "属于科室",
    "acompany_with": "并发疾病",
    "drugs_of": "在售药品",
}
```

Search with a fixed union of labels and `$query`; never interpolate `q`. Neighborhood queries may interpolate only relation names selected from `RELATION_LABELS`. Reject unknown entity types and relation types with `ValueError` before running Cypher.

- [ ] **Step 4: Implement request validation and routers**

Entity search:

- Strip `q`; require length 1–50.
- Clamp `limit` to 1–20 with FastAPI `Query` constraints.
- Return exact match before prefix match, then substring match.

Graph endpoint:

- Decode `Type:name` identifier.
- Parse comma-separated relation types.
- Default to all whitelist relations valid for the center type.
- Clamp `limit` to 1–50.
- Return complete totals and `truncated`.

- [ ] **Step 5: Register routers and run tests**

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_entity_search_api.py backend/tests/test_graph_api.py -q
```

Expected: all tests pass.

- [ ] **Step 6: Add integration smoke query against local Neo4j**

```powershell
$env:NEO4J_PASSWORD='<your-local-password>'
.\.venv\Scripts\python.exe -c "from backend.app.config import Settings; from backend.app.dependencies import build_graph; from backend.app.services.graph_service import GraphService; service=GraphService(build_graph(Settings.from_env())); print(service.search_entities('糖尿', 5))"
Remove-Item Env:\NEO4J_PASSWORD
```

Expected: output includes `糖尿病` when the medical data import is complete.

- [ ] **Step 7: Optional commit checkpoint**

If authorized:

```powershell
git add backend/app/services/graph_service.py backend/app/api/entities.py backend/app/api/graph.py backend/app/main.py backend/tests/test_entity_search_api.py backend/tests/test_graph_api.py
git commit -m "feat: expose bounded medical graph APIs"
```

---

### Task 5: Implement Structured Q&A API and Evidence Mapping

**Files:**
- Create: `backend/app/services/response_mapper.py`
- Create: `backend/app/services/qa_service.py`
- Create: `backend/app/services/examples.py`
- Create: `backend/app/api/qa.py`
- Create: `backend/app/api/examples.py`
- Modify: `backend/app/main.py`
- Modify: `chatbot_graph.py`
- Create: `backend/tests/test_response_mapper.py`
- Create: `backend/tests/test_qa_api.py`

- [ ] **Step 1: Write failing evidence mapper tests**

Create `backend/tests/test_response_mapper.py`:

```python
from backend.app.services.response_mapper import ResponseMapper


def test_maps_symptom_records_to_graph_and_evidence_path():
    mapper = ResponseMapper()
    groups = [{
        "question_type": "disease_symptom",
        "answer": "糖尿病的症状包括：多饮",
        "records": [{"m.name": "糖尿病", "r.name": "疾病症状", "n.name": "多饮"}],
    }]

    response = mapper.map_answer(
        entities={"糖尿病": ["disease"]},
        groups=groups,
    )

    assert response["graph"]["nodes"][0]["id"] == "Disease:糖尿病"
    assert response["graph"]["edges"][0]["type"] == "has_symptom"
    assert response["evidencePaths"][0]["label"] == "糖尿病 → 疾病症状 → 多饮"
```

- [ ] **Step 2: Write failing Q&A API tests**

Create `backend/tests/test_qa_api.py`:

```python
from fastapi.testclient import TestClient
from backend.app.main import create_app


class FakeQAService:
    def ask(self, question):
        assert question == "糖尿病有哪些症状？"
        return {
            "resultStatus": "success",
            "answer": "糖尿病的症状包括：多饮",
            "questionType": "disease_symptom",
            "questionTypeLabel": "疾病症状",
            "entities": [],
            "graph": {"nodes": [], "edges": [], "truncated": False, "totalNodes": 0, "totalEdges": 0},
            "evidencePaths": [],
            "suggestedQuestions": ["糖尿病需要做什么检查？"],
        }


def test_qa_returns_structured_answer():
    app = create_app(qa_service=FakeQAService())
    response = TestClient(app).post("/api/qa", json={"question": "糖尿病有哪些症状？"})
    assert response.status_code == 200
    assert response.json()["questionType"] == "disease_symptom"


def test_qa_rejects_blank_question():
    app = create_app(qa_service=FakeQAService())
    response = TestClient(app).post("/api/qa", json={"question": ""})
    assert response.status_code == 422
```

- [ ] **Step 3: Run tests and confirm mapper and endpoint are missing**

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_response_mapper.py backend/tests/test_qa_api.py -q
```

Expected: import or route failures.

- [ ] **Step 4: Implement explicit record mappings**

`ResponseMapper` must use one mapping per supported question type. For relationship answers, map the fixed aliases `m.name`, `r.name`, and `n.name` to entity IDs, relation IDs, graph data and evidence paths. For disease property answers such as cause or prevention, return the disease node with no fabricated edge and an evidence label such as `糖尿病 → 疾病病因属性`.

Define stable dictionaries:

```python
QUESTION_TYPE_LABELS = {
    "disease_symptom": "疾病症状",
    "symptom_disease": "症状相关疾病",
    "disease_cause": "疾病病因",
    "disease_acompany": "并发疾病",
    "disease_not_food": "饮食禁忌",
    "disease_do_food": "推荐饮食",
    "food_not_disease": "食物禁忌疾病",
    "food_do_disease": "食物适宜疾病",
    "disease_drug": "疾病用药",
    "drug_disease": "药品相关疾病",
    "disease_check": "疾病检查",
    "check_disease": "检查相关疾病",
    "disease_prevent": "疾病预防",
    "disease_lasttime": "治疗周期",
    "disease_cureway": "治疗方式",
    "disease_cureprob": "治愈概率",
    "disease_easyget": "易感人群",
    "disease_desc": "疾病简介",
}
```

- [ ] **Step 5: Implement QA service and examples**

`QAService.ask(question)` must:

1. Strip the question.
2. Call `classifier.classify(question)`.
3. Return `unrecognized` with curated suggestions when no entity is found.
4. Call `parser.parser_main(classification)`.
5. Call `searcher.search_main(sql_groups)`.
6. Return `no_result` without modifying graph state when records are empty.
7. Map successful records through `ResponseMapper`.

Curated examples must be immutable module data containing exactly diabetes, hypertension and breast cancer, each with three questions approved by the Spec.

- [ ] **Step 6: Register Q&A and examples routers**

The QA router uses `QuestionRequest` and `QuestionResponse`. Convert Neo4j connection failures to HTTP 503 with body:

```json
{"detail": {"code": "neo4j_unavailable", "message": "知识图谱服务暂不可用"}}
```

Do not expose exception strings from py2neo.

- [ ] **Step 7: Restore CLI compatibility through QAService**

Update `chatbot_graph.py` so `ChatBotGraph.chat_main` reads `result["answer"]` from an injected or default `QAService`. The CLI must continue to print the answer text and must not know API response models.

- [ ] **Step 8: Run backend and legacy suites**

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests -q
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Expected: all tests pass; CLI compatibility tests remain green.

- [ ] **Step 9: Optional commit checkpoint**

If authorized:

```powershell
git add backend/app/services/response_mapper.py backend/app/services/qa_service.py backend/app/services/examples.py backend/app/api/qa.py backend/app/api/examples.py backend/app/main.py backend/tests chatbot_graph.py
git commit -m "feat: expose evidence-linked medical Q&A"
```

---

### Task 6: Scaffold Vue Application and Typed API Client

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/tsconfig.json`
- Create: `frontend/tsconfig.app.json`
- Create: `frontend/tsconfig.node.json`
- Create: `frontend/index.html`
- Create: `frontend/src/main.ts`
- Create: `frontend/src/App.vue`
- Create: `frontend/src/styles.css`
- Create: `frontend/src/types/api.ts`
- Create: `frontend/src/api/client.ts`
- Create: `frontend/tests/setup.ts`
- Create: `frontend/tests/api-client.test.ts`

- [ ] **Step 1: Create package manifest with pinned major versions**

`frontend/package.json`:

```json
{
  "name": "medical-knowledge-graph-demo",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite --host 127.0.0.1",
    "build": "vue-tsc -b && vite build",
    "test": "vitest run",
    "test:watch": "vitest",
    "e2e": "playwright test"
  },
  "dependencies": {
    "cytoscape": "^3.30.0",
    "vue": "^3.5.0"
  },
  "devDependencies": {
    "@playwright/test": "^1.50.0",
    "@types/cytoscape": "^3.21.0",
    "@vitejs/plugin-vue": "^5.2.0",
    "@vue/test-utils": "^2.4.0",
    "jsdom": "^25.0.0",
    "typescript": "~5.7.0",
    "vite": "^6.0.0",
    "vitest": "^2.1.0",
    "vue-tsc": "^2.2.0"
  }
}
```

- [ ] **Step 2: Install frontend dependencies**

```powershell
pnpm --dir frontend install
```

Expected: `frontend/pnpm-lock.yaml` is created and installation succeeds.

- [ ] **Step 3: Define exact API types**

`frontend/src/types/api.ts` must mirror Spec casing exactly:

```typescript
export type EntityType = 'Disease' | 'Symptom' | 'Check' | 'Drug' | 'Food' | 'Department' | 'Producer'

export interface EntityRef { id: string; name: string; type: EntityType; typeLabel?: string }
export interface GraphNode { id: string; name: string; type: EntityType; properties: Record<string, unknown> }
export interface GraphEdge { id: string; source: string; target: string; type: string; label: string }
export interface GraphData {
  centerId: string | null
  nodes: GraphNode[]
  edges: GraphEdge[]
  truncated: boolean
  totalNodes: number
  totalEdges: number
}
export interface EvidencePath { nodeIds: string[]; edgeIds: string[]; label: string }
export interface QuestionResponse {
  resultStatus: 'success' | 'unrecognized' | 'no_result'
  answer: string
  questionType: string | null
  questionTypeLabel: string | null
  entities: EntityRef[]
  graph: GraphData
  evidencePaths: EvidencePath[]
  suggestedQuestions: string[]
}
```

- [ ] **Step 4: Write failing API client tests**

`frontend/tests/api-client.test.ts`:

```typescript
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { askQuestion, searchEntities } from '../src/api/client'

describe('api client', () => {
  beforeEach(() => vi.restoreAllMocks())

  it('encodes entity search parameters', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ items: [] }), { status: 200 }),
    )
    await searchEntities('糖尿 病')
    expect(fetchMock.mock.calls[0][0]).toBe('/api/entities/search?q=%E7%B3%96%E5%B0%BF+%E7%97%85&limit=10')
  })

  it('posts a JSON question', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ resultStatus: 'no_result' }), { status: 200 }),
    )
    await askQuestion('糖尿病有哪些症状？')
    expect(fetchMock.mock.calls[0][1]).toMatchObject({ method: 'POST' })
  })
})
```

- [ ] **Step 5: Implement typed client and error type**

`frontend/src/api/client.ts` must provide `getHealth`, `getExamples`, `searchEntities`, `getGraph`, and `askQuestion`. Use one `request<T>` helper that parses API error bodies and throws `ApiError` with `status`, `code` and user-facing `message`.

- [ ] **Step 6: Configure Vite and Vitest**

Proxy `/api` to `http://127.0.0.1:8000`. Configure Vitest with `jsdom`, `frontend/tests/setup.ts`, and Vue plugin. Keep Vite bound to `127.0.0.1`.

- [ ] **Step 7: Run tests and build**

```powershell
pnpm --dir frontend test
pnpm --dir frontend build
```

Expected: tests pass and `frontend/dist` builds without TypeScript errors.

- [ ] **Step 8: Optional commit checkpoint**

If authorized:

```powershell
git add frontend/package.json frontend/pnpm-lock.yaml frontend/vite.config.ts frontend/tsconfig*.json frontend/index.html frontend/src frontend/tests
git commit -m "feat: scaffold typed medical graph frontend"
```

---

### Task 7: Build Graph-Focused Shell and Exploration Interactions

**Files:**
- Create: `frontend/src/constants/graphStyle.ts`
- Create: `frontend/src/composables/useMedicalGraph.ts`
- Create: `frontend/src/components/AppHeader.vue`
- Create: `frontend/src/components/SystemStatus.vue`
- Create: `frontend/src/components/EntitySearch.vue`
- Create: `frontend/src/components/GraphCanvas.vue`
- Create: `frontend/src/components/GraphToolbar.vue`
- Create: `frontend/src/components/GraphLegend.vue`
- Create: `frontend/src/components/RelationFilters.vue`
- Create: `frontend/src/components/EmptyState.vue`
- Modify: `frontend/src/App.vue`
- Modify: `frontend/src/styles.css`
- Create: `frontend/tests/useMedicalGraph.test.ts`
- Create: `frontend/tests/GraphCanvas.test.ts`

- [ ] **Step 1: Write failing graph state tests**

`frontend/tests/useMedicalGraph.test.ts`:

```typescript
import { describe, expect, it } from 'vitest'
import { useMedicalGraph } from '../src/composables/useMedicalGraph'

describe('useMedicalGraph', () => {
  it('merges graph slices without duplicate nodes or edges', () => {
    const graph = useMedicalGraph()
    graph.mergeGraph({
      nodes: [{ id: 'Disease:糖尿病', name: '糖尿病', type: 'Disease', properties: {} }],
      edges: [], truncated: false, totalNodes: 1, totalEdges: 0,
    })
    graph.mergeGraph({
      nodes: [{ id: 'Disease:糖尿病', name: '糖尿病', type: 'Disease', properties: {} }],
      edges: [], truncated: false, totalNodes: 1, totalEdges: 0,
    })
    expect(graph.nodes.value).toHaveLength(1)
  })

  it('replaces highlight while preserving graph data', () => {
    const graph = useMedicalGraph()
    graph.setHighlight(['Disease:糖尿病'], ['edge-1'])
    graph.setHighlight(['Symptom:多饮'], ['edge-2'])
    expect([...graph.highlightedNodeIds.value]).toEqual(['Symptom:多饮'])
    expect([...graph.highlightedEdgeIds.value]).toEqual(['edge-2'])
  })
})
```

- [ ] **Step 2: Run test and confirm composable is missing**

```powershell
pnpm --dir frontend test -- useMedicalGraph.test.ts
```

Expected: module import fails.

- [ ] **Step 3: Implement graph composable**

Expose refs and actions:

```typescript
const nodes = ref<GraphNode[]>([])
const edges = ref<GraphEdge[]>([])
const centerId = ref<string | null>(null)
const truncated = ref(false)
const highlightedNodeIds = ref(new Set<string>())
const highlightedEdgeIds = ref(new Set<string>())

function replaceGraph(data: GraphData, nextCenterId: string): void
function mergeGraph(data: GraphData): void
function setHighlight(nodeIds: string[], edgeIds: string[]): void
function clearHighlight(): void
function reset(): void
```

Deduplicate by `id` using `Map`. Return new arrays so Vue reactivity observes updates.

- [ ] **Step 4: Implement Cytoscape adapter and visual constants**

`graphStyle.ts` must define fixed colors from the Spec and styles for:

- normal nodes and edges;
- `.highlighted` nodes and edges;
- `.dimmed` elements;
- center disease node;
- readable wrapped labels.

`GraphCanvas.vue` props:

```typescript
defineProps<{
  nodes: GraphNode[]
  edges: GraphEdge[]
  highlightedNodeIds: Set<string>
  highlightedEdgeIds: Set<string>
}>()

const emit = defineEmits<{
  nodeSelected: [node: GraphNode]
}>()
```

Initialize Cytoscape once on mount, update elements through watchers, destroy on unmount, and emit original node data on tap.

- [ ] **Step 5: Build shell components and layout A**

`App.vue` layout tracks:

```text
header: 56px
main graph region: minmax(0, 1fr)
question composer: 72px
answer drawer: overlay on right, width clamp(360px, 32vw, 480px)
```

Use full-width bands and unframed panels. Do not nest cards. Maintain stable toolbar button sizes and add tooltips for unfamiliar icons.

- [ ] **Step 6: Connect search, examples, filters and node expansion**

- Search uses 250ms debounce and aborts stale requests.
- Selecting an entity replaces the graph and sets center.
- Clicking a node calls `getGraph(node.id, activeRelations, 50)` and merges results.
- Relation filters update visibility locally; they do not delete graph data.
- Reset reloads the current center's first layer.
- Empty state shows exactly three curated examples from `/api/examples`.

- [ ] **Step 7: Write and run component tests**

`GraphCanvas.test.ts` must mock Cytoscape and verify mount, element updates, highlight class updates and destroy-on-unmount. Test `EntitySearch` stale request cancellation and the no-result state.

Run:

```powershell
pnpm --dir frontend test -- useMedicalGraph.test.ts GraphCanvas.test.ts
pnpm --dir frontend build
```

Expected: tests and build pass.

- [ ] **Step 8: Optional commit checkpoint**

If authorized:

```powershell
git add frontend/src frontend/tests/useMedicalGraph.test.ts frontend/tests/GraphCanvas.test.ts
git commit -m "feat: add interactive medical graph explorer"
```

---

### Task 8: Add Q&A Composer, Answer Drawer, and Graph Highlighting

**Files:**
- Create: `frontend/src/components/QuestionComposer.vue`
- Create: `frontend/src/components/AnswerDrawer.vue`
- Modify: `frontend/src/App.vue`
- Modify: `frontend/src/styles.css`
- Create: `frontend/tests/QuestionComposer.test.ts`
- Create: `frontend/tests/AnswerDrawer.test.ts`

- [ ] **Step 1: Write failing composer behavior tests**

`frontend/tests/QuestionComposer.test.ts`:

```typescript
import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import QuestionComposer from '../src/components/QuestionComposer.vue'

describe('QuestionComposer', () => {
  it('submits trimmed text on Enter', async () => {
    const wrapper = mount(QuestionComposer, { props: { loading: false, suggestions: [] } })
    await wrapper.get('textarea').setValue('  糖尿病有哪些症状？  ')
    await wrapper.get('textarea').trigger('keydown', { key: 'Enter' })
    expect(wrapper.emitted('submit')?.[0]).toEqual(['糖尿病有哪些症状？'])
  })

  it('does not submit on Shift+Enter', async () => {
    const wrapper = mount(QuestionComposer, { props: { loading: false, suggestions: [] } })
    await wrapper.get('textarea').setValue('糖尿病')
    await wrapper.get('textarea').trigger('keydown', { key: 'Enter', shiftKey: true })
    expect(wrapper.emitted('submit')).toBeUndefined()
  })
})
```

- [ ] **Step 2: Write failing answer drawer tests**

Test that the drawer renders answer, Chinese question type, evidence labels and disclaimer; emitting `close` must not emit any graph reset event.

- [ ] **Step 3: Run tests and confirm components are missing**

```powershell
pnpm --dir frontend test -- QuestionComposer.test.ts AnswerDrawer.test.ts
```

- [ ] **Step 4: Implement composer and drawer**

`QuestionComposer.vue`:

- Keep local draft state.
- Emit trimmed non-empty questions.
- Disable send when loading or blank.
- Keep draft on API failure; clear only after success.
- Render suggestion buttons with actual question text.

`AnswerDrawer.vue`:

- Render `QuestionResponse` only.
- Show answer, `questionTypeLabel`, entities, evidence path labels and disclaimer.
- Render `unrecognized` and `no_result` states with suggestions.
- Provide close button with accessible label.

- [ ] **Step 5: Connect Q&A state in App.vue**

On submit:

1. Set loading state without clearing graph.
2. Call `askQuestion`.
3. On success, merge response graph.
4. Replace highlight with flattened `evidencePaths` IDs.
5. Open drawer.
6. Update suggestions.
7. On failure, preserve graph, highlight and draft; show retry state.

- [ ] **Step 6: Run frontend tests and build**

```powershell
pnpm --dir frontend test
pnpm --dir frontend build
```

Expected: all tests pass and production build succeeds.

- [ ] **Step 7: Optional commit checkpoint**

If authorized:

```powershell
git add frontend/src/App.vue frontend/src/styles.css frontend/src/components/QuestionComposer.vue frontend/src/components/AnswerDrawer.vue frontend/tests/QuestionComposer.test.ts frontend/tests/AnswerDrawer.test.ts
git commit -m "feat: link medical answers to graph evidence"
```

---

### Task 9: Add System Degradation States and Presentation Polish

**Files:**
- Modify: `frontend/src/App.vue`
- Modify: `frontend/src/styles.css`
- Modify: `frontend/src/components/SystemStatus.vue`
- Modify: `frontend/src/components/EmptyState.vue`
- Modify: `frontend/src/components/GraphCanvas.vue`
- Create: `frontend/tests/App.test.ts`

- [ ] **Step 1: Write failing degradation state tests**

Test these exact behaviors in `App.test.ts`:

- API unavailable shows full-page retry state.
- Neo4j unavailable keeps shell visible but disables search and Q&A.
- Classifier unavailable leaves graph search enabled and disables Q&A only.
- Truncated graph shows “还有 N 个关系未展示”.
- Closing answer drawer preserves highlighted IDs.

- [ ] **Step 2: Implement status polling and degradation matrix**

Call `/api/health` on startup and manual retry only; do not poll continuously. Map status fields to capability flags:

```typescript
const graphEnabled = computed(() => health.value?.neo4j === 'connected')
const qaEnabled = computed(() => graphEnabled.value && health.value?.classifier === 'ready')
```

- [ ] **Step 3: Implement professional visual system**

Use CSS custom properties for neutral background, text, border, focus, status and entity colors. Requirements:

- no gradients or decorative blobs;
- no nested cards;
- 4–8px corner radii only;
- 44px minimum target size for primary interactive controls;
- stable 56px header and 72px composer;
- readable labels at 1366×768;
- focus-visible rings and keyboard navigation;
- reduced-motion media query disables graph transition animations.

- [ ] **Step 4: Run tests, build and viewport smoke test**

```powershell
pnpm --dir frontend test
pnpm --dir frontend build
```

Use browser screenshots at 1366×768, 1440×900 and 1920×1080. Verify no overlap, clipped labels, blank canvas or drawer obstruction.

- [ ] **Step 5: Optional commit checkpoint**

If authorized:

```powershell
git add frontend/src frontend/tests/App.test.ts
git commit -m "feat: polish medical graph presentation states"
```

---

### Task 10: Add End-to-End Demo, Unified Startup, and Documentation

**Files:**
- Create: `frontend/playwright.config.ts`
- Create: `frontend/e2e/demo.spec.ts`
- Modify: `docker-compose.yml`
- Modify: `.gitignore`
- Modify: `README.md`
- Modify: `AGENTS.md`

- [ ] **Step 1: Write Playwright demo test**

`frontend/e2e/demo.spec.ts`:

```typescript
import { expect, test } from '@playwright/test'

test('runs the diabetes graph and Q&A presentation flow', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByText('医疗知识图谱')).toBeVisible()
  await page.getByRole('button', { name: '糖尿病' }).click()
  await expect(page.getByText('糖尿病')).toBeVisible()

  const composer = page.getByRole('textbox', { name: '医疗问题' })
  await composer.fill('糖尿病有哪些症状？')
  await page.getByRole('button', { name: '发送问题' }).click()

  await expect(page.getByRole('complementary', { name: '答案依据' })).toBeVisible()
  await expect(page.getByText('疾病症状')).toBeVisible()
  await expect(page.locator('[data-highlighted="true"]')).not.toHaveCount(0)
})
```

- [ ] **Step 2: Configure Playwright web servers**

Start backend with:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Start frontend with `pnpm --dir frontend dev`. Reuse existing servers locally. Set base URL to `http://127.0.0.1:5173` and capture screenshots/traces on failure.

- [ ] **Step 3: Add Docker resource limits and preserve data**

Keep the existing named volume. Add conservative local development memory guidance in Compose only if Neo4j remains stable under test:

```yaml
environment:
  NEO4J_AUTH: ${NEO4J_USER:-neo4j}/${NEO4J_PASSWORD}
  NEO4J_dbms_memory_heap_initial__size: 256m
  NEO4J_dbms_memory_heap_max__size: 512m
  NEO4J_dbms_memory_pagecache_size: 256m
```

Do not run `docker compose down -v`. Verify the existing volume remains attached after restart.

- [ ] **Step 4: Update ignore rules**

Add:

```gitignore
.env
.superpowers/
frontend/node_modules/
frontend/dist/
frontend/test-results/
frontend/playwright-report/
```

- [ ] **Step 5: Rewrite the README run section with exact commands**

Document:

1. Copy `.env.example` to `.env` and set the local Neo4j password.
2. Start Neo4j with `docker compose up -d neo4j`.
3. Explain that data import runs only against an empty database.
4. Start FastAPI on `127.0.0.1:8000`.
5. Start Vite on `127.0.0.1:5173`.
6. Open `http://127.0.0.1:5173`.
7. Stop Neo4j with `docker compose stop neo4j` to free memory without deleting data.

Update `AGENTS.md` project structure and test commands to include `backend/` and `frontend/`.

- [ ] **Step 6: Run the complete verification matrix**

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pytest backend/tests --cov=backend/app --cov-report=term-missing
.\.venv\Scripts\python.exe -m compileall -q chatbot_graph.py question_classifier.py question_parser.py answer_search.py backend tests
pnpm --dir frontend test
pnpm --dir frontend build
pnpm --dir frontend e2e
git diff --check
```

Expected:

- legacy unit tests pass without resource warnings;
- backend tests pass with no untested API branch called out as a release blocker;
- frontend tests pass;
- TypeScript production build succeeds;
- Playwright diabetes flow passes in Chromium;
- no whitespace errors.

- [ ] **Step 7: Manual presentation acceptance**

At 1366×768 in Chrome and Edge:

1. Load the app with Neo4j running.
2. Select all three curated examples.
3. Run all nine curated questions.
4. Verify answer text and highlighted evidence paths agree.
5. Expand at least one node per entity type.
6. Verify relation filtering, fit, reset and drawer close.
7. Stop Neo4j and confirm the degraded state.
8. Restart Neo4j and confirm retry restores capabilities.

- [ ] **Step 8: Final diff and optional release commit**

```powershell
git status --short
git diff --stat
git diff
```

Confirm no database data, `.env`, logs, screenshots, build output or unrelated changes are staged.

If the user authorizes commits:

```powershell
git add .gitignore .env.example AGENTS.md README.md docker-compose.yml requirements.txt requirements-dev.txt backend frontend question_classifier.py question_parser.py answer_search.py chatbot_graph.py tests docs/superpowers
git commit -m "feat: add interactive medical knowledge graph demo"
```

Do not push unless the user separately requests it.

---

## Plan Self-Review

- Spec coverage: all product goals, layout A, graph interactions, Q&A evidence, local configuration, degradation states, safety boundaries, performance limits and acceptance flows map to Tasks 1–10.
- Scope: backend, frontend and end-to-end work are staged but remain one integrated MVP; every phase produces testable software.
- Security: no client Cypher, dynamic values are parameterized, relation names are whitelisted, credentials remain server-side.
- Type consistency: API field names match the Spec and `frontend/src/types/api.ts` exactly.
- Placeholder scan: the plan contains no deferred implementation markers; every task names files, tests, commands and expected results.
- Repository discipline: commit steps are conditional on explicit user authorization and push is excluded.
