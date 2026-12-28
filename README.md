# JobWatcher AI

An AI-powered job discovery and evaluation pipeline that
automatically discovers software engineering opportunities,
evaluates them against a candidate profile, and delivers
ranked job recommendations through Discord.

## Overview

Searching for software engineering opportunities across
multiple job boards can be time-consuming, especially when
filtering for specific technical qualifications, experience
levels, and employment preferences.

JobWatcher AI automates this process by combining search
engine APIs, public Applicant Tracking System (ATS) APIs,
LLM-powered evaluation, persistent storage, and automated
notifications into a unified Python application.

## Features

- Discover recently indexed job postings using the Serper
  Search API.
- Extract job descriptions from Ashby, Greenhouse, and Lever.
- Normalize job data into Pydantic models.
- Evaluate opportunities against candidate qualifications
  using Google Gemini.
- Validate LLM responses through strict structured output
  schemas.
- Rank eligible opportunities using a weighted match score.
- Prevent repeated processing through SQLite-based
  deduplication.
- Deliver formatted, color-coded Discord notifications.
- Support console output when Discord is not configured.
- Preserve notification retry eligibility when delivery fails.
- Support manual execution and scheduled cloud automation.

## Demo

JobWatcher AI delivers ranked job opportunities through
formatted Discord embeds, highlighting technical alignment,
experience requirements, employment preferences, and
compatibility scores.

![JobWatcher AI Discord notifications](docs/images/discord-notifications.png)

*Demonstration using fictional job postings and simulated
evaluation scores delivered through the application's
Discord webhook integration.*

## Architecture

```mermaid
flowchart TD
    A[Application Execution] --> B[Job Discovery]
    B --> C[Serper Search API]

    C --> D[URL Resolution]

    D --> E[Ashby]
    D --> F[Greenhouse]
    D --> G[Lever]

    E --> H[JobPosting Validation]
    F --> H
    G --> H

    H --> I{Previously Processed?}

    I -->|Yes| J[Skip Job]
    I -->|No| K[Gemini Evaluation]

    K --> L[JobEvaluation Validation]
    L --> M{Eligible?}

    M -->|No| N[Save Rejected Job]
    M -->|Yes| O[Rank Approved Matches]

    O --> P[Discord or Console]
    P --> Q{Delivery Successful?}

    Q -->|Yes| R[Save Approved Job]
    Q -->|No| S[Allow Future Retry]

    N --> T[(SQLite)]
    R --> T
    T -.-> I
```

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Application and automation logic |
| HTTPX | HTTP requests and external API integration |
| Pydantic | Data modeling and structured output validation |
| Serper API | Job discovery |
| Ashby API | Job posting extraction |
| Greenhouse API | Job posting extraction |
| Lever API | Job posting extraction |
| Google Gemini | AI-powered job evaluation |
| Beautiful Soup | HTML parsing and text extraction |
| SQLite | Persistent storage and deduplication |
| Discord Webhooks | Notification delivery |
| pytest | Automated testing |
| GitHub Actions | Continuous integration and scheduled execution |

## Project Structure

```text
job-watcher-ai/
├── job_watcher/
│   ├── extractors/
│   │   ├── ashby.py
│   │   ├── greenhouse.py
│   │   ├── lever.py
│   │   └── html_utils.py
│   ├── config.py
│   ├── database.py
│   ├── evaluation.py
│   ├── extraction.py
│   ├── models.py
│   ├── notifications.py
│   ├── prompts.py
│   ├── queries.py
│   ├── search.py
│   └── url_resolution.py
├── tests/
├── .env.example
├── .gitignore
├── main.py
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Job Evaluation and Ranking

Each extracted job is evaluated against a candidate profile
using a structured LLM prompt.

Evaluation is performed in two stages:

1. Determine whether the candidate is eligible for the role.
2. Calculate a weighted compatibility score for eligible roles.

### Scoring Criteria

| Criterion | Maximum Score |
| --- | ---: |
| Location and employment preferences | 40 |
| Technical skills alignment | 30 |
| Experience alignment | 20 |
| Target role alignment | 10 |
| **Total** | **100** |

Eligible opportunities are sorted by match score before
notification delivery.

Evaluation criteria and candidate preferences can be
customized in `job_watcher/prompts.py`.

## Getting Started

### Prerequisites

- Python 3.11 or later
- Git
- Serper API key
- Gemini API key
- Discord webhook URL (optional)

### Installation

Clone the repository:

```bash
git clone https://github.com/chrismar303/job-watcher-ai.git
cd job-watcher-ai
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

Install application dependencies:

```bash
python -m pip install -r requirements.txt
```

### Configuration

Create a `.env` file using `.env.example` as a template.

```dotenv
SEARCH_API_KEY=
LLM_API_KEY=
LLM_MODEL=gemini-3.1-flash-lite
DISCORD_WEBHOOK_URL=
```

| Variable | Description | Required |
| --- | --- | --- |
| `SEARCH_API_KEY` | Serper API credential | Yes |
| `LLM_API_KEY` | Gemini API credential | Yes |
| `LLM_MODEL` | Gemini model identifier | No |
| `DISCORD_WEBHOOK_URL` | Discord notification endpoint | No |

Never commit API credentials or webhook URLs to version control.

Review the candidate profile, evaluation rules, and your LLM
provider's data-use policies before enabling live evaluations.

### Running the Application

```bash
python main.py
```

Matching jobs are delivered through Discord when a webhook
is configured. Otherwise, results are displayed in the console.

The SQLite database is initialized automatically during
application execution.

## Discord Notifications

Approved opportunities are delivered as formatted Discord
embeds containing:

- Role title and company name
- Clickable job posting URL
- Match score
- Required experience
- Location
- Employment type
- AI-generated evaluation summary
- Applicant Tracking System source

Notifications are color-coded according to their match score.

| Score | Classification |
| --- | --- |
| 85–100 | Strong match |
| 70–84 | Good match |
| 0–69 | Lower-scoring match |

Only opportunities that pass the eligibility evaluation
are included in notifications.

## Testing

The project includes automated tests for:

- Pydantic model validation
- Search query generation
- External API request handling
- ATS URL parsing and extraction
- URL resolution
- LLM evaluation
- SQLite storage and deduplication
- Notification formatting and delivery
- Application filtering and ranking

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the test suite:

```bash
python -m pytest -v
```

The latest local verification completed with 94 passing tests.

External API calls are mocked during automated testing to
avoid unnecessary API usage and real notification delivery.

## Deployment

JobWatcher AI separates public application source code from
private deployment configuration and operational data.

```mermaid
flowchart TD
    A[Public Application Repository] --> C[GitHub Actions Runner]
    B[Private Deployment Repository] --> C

    B --> D[Repository Secrets]
    B --> E[(SQLite Database)]

    D --> C
    E --> C

    C --> F[JobWatcher AI Execution]
    F --> G[Discord Notifications]
    F --> H[Updated SQLite Database]

    H --> B
```

The private deployment repository retrieves the application
source code, installs dependencies, executes the application,
and preserves the SQLite database between executions.

The deployment workflow is designed for execution every
four hours.

### Current Deployment Status

- Local application functionality verified.
- Discord webhook delivery verified.
- Automated test suite passing locally.
- Continuous integration workflow implemented.
- Private deployment workflow implemented.
- Cloud execution verification and scheduled activation pending.

## Known Limitations

- Search results depend on search engine indexing and may
  not include every newly published opportunity.
- Some search result URLs cannot be resolved or extracted.
- LLM evaluations may produce inaccurate or inconsistent
  eligibility decisions.
- Match scores are heuristic assessments rather than
  statistical probabilities of receiving an interview.
- API usage is subject to provider quotas and pricing.
- Database-backed deduplication reduces duplicate
  notifications but does not guarantee exactly-once
  delivery during unexpected execution failures.

## Roadmap

- Expand job discovery sources.
- Improve search result resolution and extraction reliability.
- Introduce interactive Discord application tracking.
- Track application statuses and interview callbacks.
- Associate applications with resume versions.
- Provide application statistics and resume performance analytics.
- Explore job-specific resume tailoring and skill gap analysis.

## Author

Chrismar

- GitHub: https://github.com/chrismar303
- Portfolio: https://www.chrismar.dev/