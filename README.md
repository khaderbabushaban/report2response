# Report2Response

> **AI-assisted community incident reporting and routing**
>
> **Understand → Classify → Analyze → Route**

Report2Response is a web-based prototype designed to help organizations handle a large number of community reports more efficiently. Instead of relying on manual reading and routing of every report, the system uses an AI-agent workflow to understand the report, determine its domain, perform deeper domain-specific analysis, and suggest the appropriate organization.

The goal is **not to replace people**. The system turns unstructured citizen reports into structured, actionable information while keeping human review in the loop whenever the AI is uncertain or a safe automatic decision cannot be made.

---

## 1. The Problem

When many citizens submit reports at the same time, manually reviewing every report can create:

- **Delay** — urgent needs may wait too long for review.
- **Misrouting** — a report may be sent to the wrong team.
- **Unstructured information** — important details are buried inside free-form text.
- **High workload** — organizations spend time reading and categorizing reports instead of acting on them.

Report2Response addresses this workflow bottleneck by adding an AI-assisted analysis and routing layer between the citizen and the responsible organization.

---

## 2. The Core Idea

The system follows a simple pipeline:

```text
Citizen
   │
   ▼
Simple Report Form
(text + optional image + structured location)
   │
   ▼
AI Orchestrator
   │
   ├── Determine the report domain
   │
   ▼
Specialist Agent
   │
   ├── Analyze details
   ├── Determine category
   ├── Estimate severity
   ├── Extract affected people
   └── Produce a structured summary
   │
   ▼
Organization Matching
   │
   ▼
Safety / Human Review Check
   │
   ├── Confident → suggested organization
   │
   └── Uncertain → human review queue
   │
   ▼
Organization Dashboard
```

The important architectural idea is that the **Orchestrator handles routing between stages**, while **specialist agents handle domain-specific analysis**.

---

## 3. Example: From One Report to the Right Organization

A citizen submits:

> "There has been no clean water in our area for several days. Families are struggling to get drinking water."

The system can transform this into structured information such as:

```text
Domain: Water
Category: Water
Location: Gaza
Problem: Lack of clean drinking water
Severity: AI-estimated
Affected people: AI-estimated when available
Specialist Agent: WaterAgent
```

The system then looks for a registered organization responsible for that category.

If the AI is not sufficiently confident, the report is **not blindly routed**. Instead, it remains available for human review.

---

## 4. AI-Agent Architecture

### Stage 1 — Domain Routing

The first AI step determines which broad domain the report belongs to.

The implemented prototype includes specialist agents for:

- Food
- Water
- Medical / Health
- Shelter
- Energy
- Infrastructure
- Education

The presentation uses **Water, Food, Medical, and Other** as simple examples of the concept; the current implementation contains additional specialist domains.

If a domain cannot be determined confidently, the system skips specialist processing and sends the report to human review rather than guessing.

### Stage 2 — Specialist Analysis

After the domain is selected, the Orchestrator obtains the corresponding registered specialist agent.

The specialist agent performs deeper analysis, including:

- Category classification
- Severity estimation
- Affected-people extraction
- Short structured summary
- Confidence score
- Domain-specific reasoning

The application controls which agents exist through an internal registry. The language model does **not** create arbitrary agents or directly instantiate application components.

### Stage 3 — Organization Matching

The system searches its organization registry for an active organization responsible for the detected category.

Organizations in the current prototype are **Gaza-wide** and are matched by responsibility/domain rather than by geographic coverage.

The report itself stores the citizen-provided location so the responsible team can understand where the incident occurred.

### Stage 4 — Human Review / Safety Layer

Automatic routing is allowed only when the result passes the system's review conditions.

A report is sent to human review when, for example:

- The category is unclear.
- Severity cannot be determined.
- No matching organization exists.
- AI confidence is below the configured threshold.
- The AI output fails validation.

This is a **fail-closed** approach: when the system is unsure, it asks a human instead of making a risky guess.

---

## 5. Optional Image Analysis

Citizens can attach an image to a report.

When an AI API key is configured, the system can use a vision-capable model to generate a short factual caption describing visible damage or affected conditions.

The image analysis:

- Adds information to the report.
- Does not overwrite the citizen's original description.
- Does not determine the report's organization by itself.
- Avoids guessing the cause of visible damage.
- Gracefully becomes unavailable when no AI API key is configured.

Supported image types:

- JPEG
- PNG
- WebP
- GIF

Maximum image size: **8 MB**.

---

## 6. Duplicate Report Detection

The system also flags possible duplicate reports.

A new report is compared against recent, unresolved incidents using:

- Text similarity
- Category
- Governorate
- City / area

The duplicate detector covers a recent **48-hour window** and uses a similarity threshold of **0.60**.

This is only a warning for administrators and organizations.

> A possible duplicate is **never automatically merged or rejected**. A human makes the final decision.

---

## 7. User Roles

### Citizen

Citizens do not need an account to submit a report.

They can provide:

- Report description
- Governorate
- City / area
- Detailed address (optional)
- Number of affected people (optional)
- Contact information (optional)
- Image (optional)

The location is selected and validated by the application rather than being guessed by the AI.

### Administrator

Administrators can:

- View all incidents.
- Open the human-review queue.
- Review AI results.
- Correct category/severity/affected-people information.
- Assign an organization.
- Add administrator notes.
- Manage the organization registry.

### Organization

Organization users can:

- See incidents assigned to their organization.
- Open incident details.
- Review the structured report information.
- Update incident status.

The organization workflow supports:

```text
NEW → IN_PROGRESS → RESOLVED
```

---

## 8. Organization Registry

The demo seed data includes organizations responsible for areas such as:

| Organization responsibility | Example scope |
|---|---|
| Food Assistance | Food shortages and distribution |
| Water & Sanitation | Water availability and quality |
| Sanitation & Waste | Waste, sanitation and sewage |
| Medical & Healthcare | Medical supplies and healthcare access |
| Shelter & Housing | Shelter, housing damage and accommodation |
| Energy & Utilities | Electricity, fuel and power outages |
| Infrastructure | Roads and public infrastructure |
| Telecommunications | Internet and mobile network outages |
| Education | Schools and education services |

All demo organizations are configured as Gaza-wide organizations and are matched by responsibility rather than geographic area.

---

## 9. Main Features

### Citizen reporting
- Public report submission
- Structured location selection and validation
- Optional image attachment
- Optional affected-people count
- Optional reporter contact

### AI processing
- Two-stage AI-agent workflow
- Orchestrator/domain routing
- Specialist domain agents
- Structured AI output
- Confidence scoring
- Severity estimation
- Summary generation

### Intelligent routing
- Organization registry
- Automatic organization suggestion
- Human review fallback
- Active-organization validation

### Review and reliability
- Human-in-the-loop safety policy
- AI output validation with Pydantic
- Possible duplicate detection
- Admin review queue
- Incident status lifecycle

### Dashboard experience
- Admin dashboard
- Organization dashboard
- Incident table
- Incident details
- Analytics
- Map/location visualization
- Animated UI components

---

## 10. Technology Stack

### Backend

- Python
- FastAPI
- SQLAlchemy
- Pydantic
- JWT authentication
- Anthropic API
- SQLite by default
- PostgreSQL-compatible configuration for deployment

### Frontend

- React
- TypeScript
- Vite
- React Router
- React Leaflet / Leaflet
- Motion
- Lucide React

### AI Layer

The application is structured around:

```text
AI Domain Router
       ↓
Orchestrator
       ↓
Registered Specialist Agent
       ↓
Structured Validation
       ↓
Organization Matching
       ↓
Safety / Human Review
```

If an AI API key is unavailable, the domain-routing layer has a deterministic keyword-based fallback so the application can still operate without network access or AI credentials.

---

## 11. Project Structure

```text
report2response/
│
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   │   ├── orchestrator.py
│   │   │   ├── domain_router.py
│   │   │   ├── safety.py
│   │   │   ├── duplicate_detector.py
│   │   │   ├── image_expert.py
│   │   │   └── domains/
│   │   │       ├── food_agent.py
│   │   │       ├── water_agent.py
│   │   │       ├── medical_agent.py
│   │   │       ├── shelter_agent.py
│   │   │       ├── energy_agent.py
│   │   │       ├── infrastructure_agent.py
│   │   │       └── education_agent.py
│   │   ├── routers/
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── auth.py
│   │   ├── database.py
│   │   └── seed.py
│   ├── tests/
│   ├── uploads/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── assets/
│   │   └── lib/
│   ├── public/
│   └── package.json
│
└── README.md
```

---

## 12. Quick Start

### Prerequisites

Recommended:

- Python 3.11+
- Node.js 18+
- npm

### 1. Clone / extract the project

```bash
cd report2response
```

### 2. Start the backend

```bash
cd backend

python -m venv venv
```

#### Windows

```bash
venv\Scripts\activate
```

#### macOS / Linux

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create environment configuration:

```bash
cp .env.example .env
```

On Windows Command Prompt, use:

```cmd
copy .env.example .env
```

Seed the demo database:

```bash
python -m app.seed
```

Start FastAPI:

```bash
uvicorn app.main:app --reload
```

Backend:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

### 3. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create the frontend environment file:

```bash
cp .env.example .env
```

Then start Vite:

```bash
npm run dev
```

Frontend:

```text
http://localhost:5173
```

---

## 13. AI Configuration

The backend reads its configuration from `.env`.

Important settings include:

```env
DATABASE_URL=sqlite:///./report2response.db
JWT_SECRET=change-this-in-real-deployments
LLM_API_KEY=
LLM_MODEL=claude-sonnet-4-6
AI_CONFIDENCE_THRESHOLD=0.75
FRONTEND_URL=http://localhost:5173
```

If `LLM_API_KEY` is configured, the application uses the configured Anthropic model for AI analysis.

If no API key is configured:

- The application still runs.
- Domain routing can fall back to deterministic keyword matching.
- Image captioning becomes a no-op.
- Reports can still be handled through the normal application and human-review workflow.

> Never commit real API keys, JWT secrets, passwords, or production credentials to a public repository.

---

## 14. Demo Accounts

Running `python -m app.seed` creates demo organizations and accounts.

| Role | Login |
|---|---|
| Admin | `admin@report2response.example.com` |
| Water organization | `water-org@report2response.example.com` |
| Health organization | `health-org@report2response.example.com` |
| Roads organization | `roads-org@report2response.example.com` |
| Shelter organization | `shelter-org@report2response.example.com` |
| Telecom organization | `telecom-org@report2response.example.com` |

The seed script also creates additional organization accounts, including Food, Sanitation, Energy, Infrastructure, and Education.

The demo passwords are defined in `backend/app/seed.py`.

**These are development/demo credentials only. Change them before any real deployment.**

---

## 15. API Overview

The main backend areas include:

```text
POST   /api/reports
POST   /api/reports/{incident_id}/image

GET    /api/admin/incidents
GET    /api/admin/review
PATCH  /api/admin/incidents/{incident_id}/review

GET    /api/admin/organizations
POST   /api/admin/organizations
PATCH  /api/admin/organizations/{org_id}

GET    /api/organization/incidents
GET    /api/organization/incidents/{incident_id}
PATCH  /api/organization/incidents/{incident_id}/status
```

Authentication uses bearer tokens for protected administrator and organization operations.

---

## 16. Data Flow and Trust Boundaries

A key design decision is to keep different kinds of information separate.

### Citizen-provided data

The citizen supplies:

- Original report text
- Structured location
- Optional affected-people count
- Optional contact information
- Optional image

### AI-derived data

The AI can produce:

- Domain
- Category
- Severity
- Summary
- Affected-people extraction
- Confidence
- Reasoning
- Specialist agent used

### Application-controlled data

The application controls:

- Which agents exist
- Which organization is registered for each category
- Whether an organization is active
- Whether human review is required
- User permissions
- Incident status

This separation helps prevent the language model from directly controlling application permissions or inventing organizations and agents.

---

## 17. Human-in-the-Loop Principle

Report2Response is intentionally designed as **more than a chatbot**.

The AI's job is to accelerate:

```text
Unstructured report
       ↓
Structured information
       ↓
Possible routing decision
```

The human's job remains important for:

- Ambiguous reports
- Low-confidence results
- Missing organization matches
- Corrections
- Final review of uncertain cases
- Operational decisions

This makes the system an **AI-assisted workflow**, rather than an autonomous decision-maker.

---

## 18. Testing

The backend includes automated tests covering areas such as:

- Complaint analysis
- Authentication and organizations
- Automatic workflow
- Multi-agent routing
- Admin review workflow
- Location validation
- Phase 8 features

Run the test suite from the backend directory:

```bash
pytest
```

---

## 19. Project Presentation Alignment

The project presentation focuses on four simple ideas:

### 1. The Problem

**Too many reports. Not enough time.**

Manual review can lead to delay and misrouting.

### 2. The Idea

**An AI Agent System That Understands and Routes Reports**

```text
UNDERSTAND → CLASSIFY → ANALYZE → ROUTE
```

### 3. A Real Example

A water-related report is analyzed, recognized as a water problem, processed by the Water specialist, and made available to the relevant organization dashboard.

### 4. Why It Matters

- Faster routing
- Better categorization
- Structured information
- Humans stay in control
- Multiple agents work as one system

The presentation's high-level message is intentionally simple; the implementation underneath provides the detailed workflow described in this README.

---

## 20. Current Scope and Limitations

This repository is a **prototype / course project**, not a production emergency-response platform.

Important limitations include:

- Demo organizations and credentials are seeded locally.
- The default database is SQLite.
- AI output depends on the configured model/API.
- The rule-based fallback is intentionally simpler than the LLM workflow.
- Duplicate detection is a heuristic signal, not a definitive duplicate classifier.
- Image analysis produces a factual caption rather than a complete visual investigation.
- Organization matching is responsibility-based and Gaza-wide in the current prototype.
- No automatic email notification workflow is required for routing.
- Real deployment would require stronger secret management, production database configuration, access controls, logging, monitoring, backups, rate limiting, and privacy/security review.

---

## 21. Future Improvements

Possible next steps include:

1. Add more specialized agents as new report domains appear.
2. Improve multilingual Arabic/English report handling.
3. Add stronger semantic duplicate detection using embeddings.
4. Add priority queues for high-severity incidents.
5. Add notification integrations for organizations.
6. Add audit logs for every AI and human routing decision.
7. Add evaluation datasets and measurable routing metrics.
8. Add production-grade PostgreSQL deployment.
9. Add stronger privacy controls and data-retention policies.
10. Add human feedback loops to improve agent performance over time.

---

## 22. Project Message

> **Report2Response turns community reports into structured, actionable information — helping the right people see the right reports faster, while keeping humans in control.**
