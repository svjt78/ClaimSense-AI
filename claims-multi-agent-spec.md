# ClaimSense AI – Multi‑Agent Claims Orchestrator  
## Full Technical Specification (Flat‑File / JSON Storage Only)

### 1. Overview
This document defines the complete technical specification for **ClaimSense AI**, a sequential multi‑agent claims triage system powered by GPT‑3.5, using:

- **Backend:** FastAPI  
- **Frontend:** Next.js + Tailwind CSS  
- **LLM:** OpenAI GPT‑3.5  
- **Storage:** *Flat files / JSON only (NO Postgres, NO database)*  

The system runs a 6‑agent pipeline:
1. FNOL Intake Agent  
2. Coverage Interpretation Agent  
3. Evidence Summarization Agent  
4. Complexity & Triage Agent  
5. Next Best Action Agent  
6. Customer Communication Agent  

---

### 2. Architecture (Database‑Free)
```
Next.js UI → FastAPI → Orchestrator → Agents → JSON Output
```

All data flows through a shared **ClaimContext** object.  
No DB. Optional persistence uses JSON files under `backend/data/`.

---

### 3. Backend Structure

```
backend/
  main.py
  orchestrator.py
  context.py
  llm_client.py
  storage.py
  agents/
    base.py
    intake_agent.py
    coverage_agent.py
    evidence_agent.py
    triage_agent.py
    nba_agent.py
    comm_agent.py
  data/
    runs/
    samples/
```

---

### 4. ClaimContext Model (Pydantic)
```python
class ClaimContext(BaseModel):
    fnol_text: str
    policy_text: str
    adjuster_notes: str
    intake: dict | None = None
    coverage: dict | None = None
    evidence: dict | None = None
    triage: dict | None = None
    next_best_action: dict | None = None
    customer_comm: dict | None = None
    logs: list[str] = []
    flags: dict[str, Any] = {}
```

---

### 5. Agents  
Each agent:
- Reads ClaimContext  
- Calls GPT‑3.5 with its system+user prompts from `.md` specs  
- Produces strict JSON according to schema  
- Writes back into ClaimContext  
- Appends a log entry  

Agents:
- IntakeAgent  
- CoverageAgent  
- EvidenceAgent  
- TriageAgent  
- NextBestActionAgent  
- CustomerCommAgent  

---

### 6. Orchestrator
Sequential pipeline:

```python
for agent in agents:
    await agent.run(ctx)
```

No branching, no parallelism.

---

### 7. LLM Client
- Uses GPT‑3.5  
- Strict JSON output enforcement  
- Retry once on invalid JSON  
- Temperature = 0.1  

---

### 8. Storage (Flat‑File)
No DB. All persistence uses JSON files:

**Save runs:**
```
backend/data/runs/<uuid>.json
```

**Save sample data (optional):**
```
backend/data/samples/*.json
```

`storage.py` exposes:
```python
def save_run(run_dict): ...
def load_sample(name): ...
```

---

### 9. FastAPI Endpoint
`POST /claims/triage`  
Returns all agent outputs + logs.

`GET /health` returns `{ "status": "ok" }`.

CORS enabled for localhost:3000.

---

### 10. Frontend (Next.js + Tailwind)
One‑page UI:
- 3 Textareas: FNOL, Policy, Notes  
- “Run Triage” button  
- Display 6 agent output cards  

Dark theme with Tailwind.

---

### 11. No Database Rule (Critical)
- NO Postgres  
- NO SQLite  
- NO ORM  
- NO Prisma  
- ONLY flat files + JSON  

---

### 12. Summary
This design enables a polished, interview‑ready prototype demonstrating multi‑agent orchestration, reasoning, and claims domain expertise **without needing any database or infrastructure**.
