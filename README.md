# ClaimSense AI – Multi-Agent Claims Triage System

A production-quality multi-agent claims triage system powered by OpenAI GPT-3.5-turbo with ML-based predictions and configurable rule engine. The system processes insurance claims through sequential AI agents to provide comprehensive analysis, risk assessments, and actionable recommendations with full explainability.

## Architecture

- **Backend**: FastAPI (Python 3.12) with async support
- **Frontend**: Next.js 14 + TypeScript + Tailwind CSS
- **LLM**: OpenAI GPT-3.5-turbo (JSON mode)
- **ML Models**: scikit-learn + SHAP for fraud & litigation prediction
- **Rule Engine**: Configurable metrics with visual rule builder
- **Storage**: Flat files (JSON) only - NO database
- **Real-time**: Server-Sent Events (SSE) for live progress
- **Infrastructure**: Docker Compose with hot reload
- **Ports**: Frontend on 3008, Backend on 8008

## Agent Pipeline

The system runs a sequential 8-agent pipeline with explainability and reporting:

### Primary Agents (Sequential)
1. **FNOL Intake Agent** - Extracts structured claim data from raw text
2. **Coverage Interpretation Agent** - Evaluates claim against policy
3. **Evidence Summarization Agent** - Analyzes adjuster notes and evidence
4. **Complexity & Triage Agent** - Classifies complexity and recommends routing
5. **Next Best Action Agent** - Recommends concrete actions for claims team
6. **Customer Communication Agent** - Generates customer-facing communications

### Meta Agents (Post-Processing)
7. **Explainability Agent** - Provides detailed reasoning, confidence levels, and decision traceability for all agents
8. **Report Agent** - Generates consolidated executive summary and comprehensive analysis

## Advanced Features

### 🔍 Explainability & Transparency
- **Detailed Reasoning Chains** - Step-by-step logic for each agent's decisions
- **Evidence Weighting** - Shows which facts influenced decisions and their importance (High/Medium/Low)
- **Confidence Assessments** - AI-driven confidence levels (High/Medium/Low) with justifications
- **Alternatives Considered** - Documents decision paths not taken and why
- **Cross-Agent Insights** - Identifies how upstream agents influenced downstream decisions
- **Complete Audit Trail** - Traceable path from input facts to final recommendations
- **Uncertainty Factors** - Explicitly identifies gaps, conflicts, and ambiguities

### 🤖 ML-Powered Analytics
- **Fraud Risk Prediction** - ML model predicting fraud probability (0-100%) with SHAP explainability
- **Litigation Probability** - ML model predicting litigation likelihood (0-100%) with feature importance
- **Top Contributing Features** - Shows which claim characteristics drive predictions
- **Model Confidence** - Transparent model performance metrics (R², MAE)

### 📊 Configurable Rule Engine
- **Business Rule Management** - No-code rule configuration via REST API or UI
- **Dynamic Metrics** - Settlement Likelihood, Customer Satisfaction (expandable)
- **Conditional Logic** - Complex conditions with AND/OR operators
- **Priority-Based Execution** - Rules fire in configurable order
- **Adjustment Types** - Add, subtract, multiply, set, or percentage-based adjustments
- **Real-time Validation** - Immediate feedback on rule conflicts and errors
- **Rule Testing** - Test rules against sample claims before deploying

### 📈 Comprehensive Analytics Dashboard
- **Key Metrics** - Estimated claim value, risk score, complexity score, processing time
- **Risk Indicators** - Visual risk assessment with color-coded severity levels
- **Comparative Analytics** - Percentile comparisons against similar claims
- **Cost Breakdown** - Estimated cost distribution across categories
- **Historical Trends** - Insights based on claim patterns and characteristics
- **Attention Flags** - Automated alerts for high-priority issues

### ⚡ Real-time Progress Tracking
- **Live Updates** - Server-Sent Events (SSE) streaming for instant feedback
- **Agent-Level Status** - Track each agent's progress (pending/in_progress/completed/failed)
- **Progress Percentage** - Visual progress bar showing pipeline completion
- **Execution Logs** - Real-time log streaming during processing
- **Error Handling** - Graceful degradation with partial results on failures

## Prerequisites

- Docker & Docker Compose
- OpenAI API key

## Quick Start

### 1. Configure Environment

Edit the `.env` file in the root directory and add your OpenAI API key:

```bash
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 2. Start the Application

```bash
docker-compose up --build
```

This will:
- Build both backend and frontend containers
- Start FastAPI backend on http://localhost:8008
- Start Next.js frontend on http://localhost:3008
- Enable hot reload for development

### 3. Access the Application

Open your browser to **http://localhost:3008**

## Usage

1. **Enter Claim Information**:
   - **FNOL Text**: Raw first notice of loss description
   - **Policy Text**: Policy coverage details
   - **Adjuster Notes**: Evidence, photos, observations

2. **Run Triage**: Click the "Run Triage" button

3. **View Results**: The system will display:
   - Outputs from all 6 agents
   - Color-coded cards for each agent
   - Expandable JSON views
   - Execution logs

## Sample Test Data

Example FNOL text:
```
My name is John Davis. Yesterday evening, I was rear-ended at a stoplight in Atlanta, Georgia. My car bumper is damaged but the vehicle is drivable. No one was injured, and the police came to the scene and filed a report. This is an auto claim on my personal policy.
```

Example Policy text:
```
This auto policy provides collision coverage for direct physical loss to the insured vehicle caused by collision with another vehicle or object, subject to a $500 deductible. Coverage applies only when the policy is in force as of the date of loss. Exclusions include intentional damage, racing, and use of the vehicle for hire.
```

Example Adjuster Notes:
```
Insured states he was rear-ended at a red light, minor bumper damage only. Photos show a dent on the rear bumper with no visible frame damage. No injuries reported at scene. Insured mentioned he might see a doctor "just in case" if neck soreness continues. No witnesses listed. Police report number was not provided, but insured said officers were on site.
```

## Development

### Hot Reload

Both backend and frontend support hot reload:

- **Backend**: Modify any `.py` file - uvicorn will auto-reload
- **Frontend**: Modify any `.tsx` file - Next.js will hot-reload instantly

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend
```

### Stopping the Application

```bash
docker-compose down
```

## API Endpoints

### Backend API (http://localhost:8008)

#### Claims Processing
- `POST /claims/triage` - Submit claim for triage (returns run_id immediately)
- `GET /claims/triage/status/{run_id}` - Poll for triage progress and status
- `GET /claims/triage/stream/{run_id}` - SSE stream for real-time updates
- `GET /claims/runs` - List recent claim runs (paginated)
- `GET /claims/runs/{run_id}` - Get specific run by ID

#### ML Predictions
- `POST /ml/predictions` - Get fraud risk and litigation probability predictions
  - Request: Claim data with agent outputs
  - Response: ML predictions with SHAP explainability

#### Analytics
- `POST /analytics/evaluate` - Evaluate all analytics (ML + rule-based metrics)
  - Request: Claim data including intake, coverage, evidence, triage
  - Response: Combined ML metrics and rule-based metrics with factors

#### Rule Management
- `GET /rules/config` - Get current rule configuration
- `POST /rules/config` - Update and save rule configuration
- `POST /rules/validate` - Validate rules without saving
- `GET /rules/available-fields` - Get available claim fields for conditions

#### Utilities
- `GET /health` - Health check endpoint
- `GET /docs` - Auto-generated API documentation (Swagger UI)

## Project Structure

```
ClaimSense AI/
├── .env                          # Environment variables
├── docker-compose.yml            # Docker orchestration
├── README.md                     # User documentation (this file)
├── CLAUDE.md                     # AI assistant development guide
├── AGENTS.md                     # Agent pipeline reference
├── ML_MODEL_EXPLAINABILITY.md    # ML model documentation
├── RULE_MANAGEMENT_USER_GUIDE.md # Rule configuration guide
├── backend/
│   ├── main.py                   # FastAPI app + all endpoints
│   ├── orchestrator.py           # Agent pipeline orchestration
│   ├── context.py                # ClaimContext shared data model
│   ├── llm_client.py             # OpenAI wrapper with retry logic
│   ├── storage.py                # JSON file storage
│   ├── progress_store.py         # In-memory progress tracking
│   ├── ml_predictor.py           # ML prediction service
│   ├── config.py                 # Configuration settings
│   ├── agents/
│   │   ├── base.py               # Abstract base agent class
│   │   ├── intake_agent.py       # FNOL Intake
│   │   ├── coverage_agent.py     # Coverage Interpretation
│   │   ├── evidence_agent.py     # Evidence Summarization
│   │   ├── triage_agent.py       # Complexity & Triage
│   │   ├── nba_agent.py          # Next Best Action
│   │   ├── comm_agent.py         # Customer Communication
│   │   ├── explainability_agent.py # Explainability & Transparency
│   │   └── report_agent.py       # Consolidated Reporting
│   ├── rule_engine/
│   │   ├── schema.py             # Pydantic models for rules
│   │   ├── evaluator.py          # Condition evaluation logic
│   │   ├── engine.py             # Main rule execution engine
│   │   └── validator.py          # Configuration validation
│   ├── ml/
│   │   ├── generate_training_data.py # Synthetic data generator
│   │   ├── train_fraud_model.py      # Fraud risk model training
│   │   ├── train_litigation_model.py # Litigation model training
│   │   └── models/               # Trained ML models (.pkl)
│   ├── config/
│   │   └── metric_rules.json     # Rule engine configuration
│   ├── data/
│   │   ├── runs/                 # Saved claim runs (JSON)
│   │   └── samples/              # Sample test claims
│   └── tests/
│       ├── test_rule_engine.py   # Rule engine unit tests
│       └── test_integration_e2e.py # End-to-end tests
└── frontend/
    ├── app/
    │   ├── page.tsx              # Main home page
    │   ├── layout.tsx            # Root layout
    │   ├── rules/
    │   │   └── page.tsx          # Rule management UI
    │   └── api/
    │       ├── client.ts         # Backend API client
    │       └── rules.ts          # Rules API client
    └── components/
        ├── TriageForm.tsx        # Input form
        ├── ResultsDisplay.tsx    # Main results container
        ├── LogPanel.tsx          # Real-time progress display
        ├── AgentOutputCard.tsx   # Agent output display
        ├── ExplainabilityPanel.tsx # Explainability UI
        ├── AgentExplanation.tsx  # Per-agent explanation
        ├── EvidenceWeightingTable.tsx # Evidence factors
        ├── AuditTrail.tsx        # Decision timeline
        ├── ConsolidatedReport.tsx # Executive summary
        ├── ClaimAnalytics.tsx    # Analytics dashboard
        └── RuleManagement/       # Rule builder components
            ├── RuleConfigDashboard.tsx
            ├── RuleBuilder.tsx
            ├── ConditionEditor.tsx
            └── RuleTester.tsx
```

## Technical Details

### Backend

- **Framework**: FastAPI with async support
- **Validation**: Pydantic V2 for type safety
- **LLM Integration**: Direct OpenAI API calls (no LangChain)
- **JSON Mode**: Enforced strict JSON output from GPT-3.5
- **Temperature**: Fixed at 0.1 for consistency
- **Retry Logic**: 1 retry on JSON parse errors
- **Storage**: Flat JSON files under `backend/data/runs/`

### Frontend

- **Framework**: Next.js 14 with App Router
- **Styling**: Tailwind CSS dark theme
- **TypeScript**: Full type safety
- **State Management**: React hooks
- **API Calls**: Native fetch with error handling

### Key Features

✅ **No Database** - All persistence uses flat JSON files
✅ **Hot Reload** - Fast development iteration
✅ **Type Safe** - Pydantic + TypeScript strict mode
✅ **Exact Spec Adherence** - All agent prompts copied from spec files
✅ **Production Ready** - Error handling, logging, validation
✅ **Developer Friendly** - Clear logs, expandable JSON, helpful errors
✅ **Explainable AI** - Complete transparency into decision-making
✅ **ML-Powered** - Fraud and litigation predictions with SHAP
✅ **Configurable Rules** - No-code business rule management
✅ **Real-time Updates** - SSE streaming for live progress
✅ **Comprehensive Analytics** - Multi-dimensional claim analysis

## Advanced Usage

### ML Model Training

Train custom fraud risk and litigation probability models:

```bash
# Generate synthetic training data
python backend/ml/generate_training_data.py

# Train fraud risk model
python backend/ml/train_fraud_model.py

# Train litigation probability model
python backend/ml/train_litigation_model.py

# Train both models
python backend/ml/train_models.py
```

Models are saved to `backend/ml/models/` and automatically loaded on backend startup.

### Rule Management

#### Via Web UI
1. Navigate to `http://localhost:3008/rules`
2. Use the visual rule builder to create conditions and adjustments
3. Test rules against sample claims
4. Save configuration (automatically validated)

#### Via API
```bash
# Get current configuration
curl http://localhost:8008/rules/config

# Validate new configuration
curl -X POST http://localhost:8008/rules/validate \
  -H "Content-Type: application/json" \
  -d @new_config.json

# Save configuration
curl -X POST http://localhost:8008/rules/config \
  -H "Content-Type: application/json" \
  -d @new_config.json
```

#### Via File
Edit `backend/config/metric_rules.json` directly and restart backend.

### Accessing Explainability Data

The Explainability Agent provides detailed insights into each agent's decision-making:

```javascript
// Frontend: Available in results.explainability
const explainability = results.explainability;

// Per-agent reasoning
const intakeExplanation = explainability.agent_explanations.intake;
console.log(intakeExplanation.reasoning_chain);
console.log(intakeExplanation.evidence_weighting);
console.log(intakeExplanation.confidence_level);

// Cross-agent insights
console.log(explainability.cross_agent_insights);

// Complete audit trail
console.log(explainability.audit_trail);
```

### Analytics Integration

Fetch comprehensive analytics for a claim:

```bash
# Get ML predictions
curl -X POST http://localhost:8008/ml/predictions \
  -H "Content-Type: application/json" \
  -d '{
    "intake": {...},
    "coverage": {...},
    "evidence": {...},
    "triage": {...}
  }'

# Get all analytics (ML + rule-based)
curl -X POST http://localhost:8008/analytics/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "intake": {...},
    "coverage": {...},
    "evidence": {...},
    "triage": {...}
  }'
```

### Real-time Progress Tracking

#### Using SSE (Recommended)
```javascript
const eventSource = new EventSource(`http://localhost:8008/claims/triage/stream/${run_id}`);

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);

  if (data.event_type === 'log') {
    console.log('Log:', data.message);
  } else if (data.event_type === 'progress') {
    console.log(`Progress: ${data.progress_percentage}%`);
    console.log('Current Agent:', data.current_agent);
  } else if (data.event_type === 'status_update') {
    console.log('Status:', data.status);
    if (data.status === 'completed') {
      console.log('Result:', data.result);
    }
  }
};
```

#### Using Polling
```javascript
const pollStatus = async (run_id) => {
  const response = await fetch(`http://localhost:8008/claims/triage/status/${run_id}`);
  const status = await response.json();

  console.log(`Status: ${status.status}`);
  console.log(`Progress: ${status.progress_percentage}%`);
  console.log('Logs:', status.logs);
  console.log('Agent Statuses:', status.agent_statuses);

  if (status.status === 'completed') {
    return status.result;
  }
};
```

## Troubleshooting

### Backend won't start
- Check that your `OPENAI_API_KEY` is set in `.env`
- Verify Docker is running
- Check logs: `docker-compose logs backend`

### Frontend can't connect to backend
- Ensure backend is running and healthy: http://localhost:8008/health
- Check CORS settings in `backend/main.py`
- Verify `NEXT_PUBLIC_API_URL` is set correctly

### Agent pipeline fails
- Check OpenAI API key is valid and has credits
- Review execution logs in the UI
- Check backend logs for detailed error messages
- Verify JSON mode is working (GPT-3.5-turbo supports it)
- Check for agent validation errors in logs

### ML predictions fail
- Ensure ML models are trained: `python backend/ml/train_models.py`
- Verify `.pkl` files exist in `backend/ml/models/`
- Check model loading logs on backend startup
- Validate claim data structure matches expected features

### Rule engine errors
- Use `/rules/validate` endpoint to check configuration
- Verify field paths exist in claim data
- Check operator compatibility (e.g., `greater_than` for numbers only)
- Review `backend/config/metric_rules.json` for syntax errors

### SSE stream disconnects
- Check backend is running and healthy
- Verify run_id is valid
- Look for errors in browser console
- Fall back to polling if SSE is blocked by network

### Hot reload not working
- Ensure volume mounts are correct in `docker-compose.yml`
- On Windows, you may need to enable file sharing in Docker settings
- Check that files aren't excluded by `.dockerignore`

## Testing

### Run Backend Tests

```bash
cd backend

# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_rule_engine.py -v

# Run specific test
pytest tests/test_rule_engine.py::test_evaluate_metric -v

# Run integration tests
pytest tests/test_integration_e2e.py -v
```

### Manual Testing with Sample Data

Sample claims are available in `backend/data/samples/`:
- `sample-auto-simple.json` - Simple auto claim
- `sample-auto-complex.json` - Complex auto claim with multiple parties
- `sample-property-water.json` - Property water damage claim
- `sample-auto-fraud.json` - Suspicious claim with fraud indicators

Use these via the UI or API for testing different scenarios.

## Performance

### Expected Metrics
- **Full pipeline completion**: 30-45 seconds (8 agents including explainability and report)
- **Primary 6-agent pipeline**: 20-30 seconds
- **Per-agent LLM call**: 3-5 seconds
- **ML predictions**: < 1 second
- **Rule evaluation**: < 100ms
- **Frontend initial load**: < 2 seconds
- **API response time**: < 1 second (excluding LLM and ML processing)
- **SSE latency**: < 100ms (real-time updates)

### Performance Optimization Tips
- Use SSE streaming for better user experience during long-running triage
- ML models are loaded once at startup (< 1s overhead per prediction)
- Rule engine caches configuration in memory
- JSON storage is fast for reads (< 10ms per file)
- Consider switching to GPT-4 for higher quality at cost of speed (2-3x slower)

## Documentation

Comprehensive documentation is available:

- **[README.md](README.md)** (this file) - User guide and quick start
- **[CLAUDE.md](CLAUDE.md)** - AI assistant development guide with architecture details
- **[AGENTS.md](AGENTS.md)** - Agent pipeline reference and implementation notes
- **[ML_MODEL_EXPLAINABILITY.md](ML_MODEL_EXPLAINABILITY.md)** - ML model training and SHAP explainability
- **[RULE_MANAGEMENT_USER_GUIDE.md](RULE_MANAGEMENT_USER_GUIDE.md)** - Rule engine configuration guide
- **[CLAIM_ANALYTICS_DOCUMENTATION.md](CLAIM_ANALYTICS_DOCUMENTATION.md)** - Analytics dashboard documentation
- **Agent Spec Files** - `agent-*.md` files contain detailed agent prompts and schemas

## Future Enhancements

Potential areas for expansion:

- **Database Integration** - PostgreSQL or MongoDB for production scale
- **User Authentication** - OAuth2/JWT for multi-tenant support
- **Advanced ML Models** - Deep learning models for improved accuracy
- **Real-time Collaboration** - Multiple adjusters viewing same claim
- **Mobile App** - React Native mobile interface
- **Workflow Automation** - Auto-assign claims based on triage results
- **Integration APIs** - Connect to policy management systems, CRMs
- **Advanced Reporting** - Executive dashboards and trend analysis
- **A/B Testing Framework** - Test different agent prompts and rules
- **Performance Monitoring** - APM integration (Datadog, New Relic)

## Contributing

This is a production reference implementation. For contributions:

1. Follow existing code conventions (see [CLAUDE.md](CLAUDE.md))
2. Write tests for new features
3. Update documentation
4. Ensure backward compatibility
5. Test with sample claims before submitting

## License

Proprietary - All rights reserved

## Support

For issues:
1. Check the [Troubleshooting](#troubleshooting) section above
2. Review logs: `docker-compose logs -f`
3. Consult [CLAUDE.md](CLAUDE.md) for development details
4. Test with sample claims in `backend/data/samples/`

---

**Version:** 2.0
**Last Updated:** 2025-12-10
**Compatible with:** Python 3.12, Node.js 18+, Docker 24+
