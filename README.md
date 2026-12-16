<div align="center">

# TalentFlow-HR-Recruitment-Applicant-Management-Platform


**A Django-based recruitment and applicant-management platform: public careers portal, application tracking, transparent candidate scoring and an HR workspace.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.x%20%7C%206.x-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django%20REST%20Framework-3.15%2B-A30000)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/tests-42%20passing-3e9d2c)
![Status](https://img.shields.io/badge/status-prototype-orange)

</div>

---

## Table of Contents

1. [Overview](#1-overview)
2. [Project Objectives & Target Users](#2-project-objectives--target-users)
3. [Technology Stack](#3-technology-stack)
4. [Problems Addressed & Solutions](#4-problems-addressed--solutions)
5. [Features & Functional Modules](#5-features--functional-modules)
6. [System Architecture](#6-system-architecture)
7. [Recruitment Workflow](#7-recruitment-workflow)
8. [Detailed System Flowcharts](#8-detailed-system-flowcharts)
9. [Database Design](#9-database-design)
10. [Application Screenshots & UI Showcase](#10-application-screenshots--ui-showcase)
11. [Project Structure](#11-project-structure)
12. [Installation & Setup](#12-installation--setup)
13. [Configuration](#13-configuration)
14. [API Reference](#14-api-reference)
15. [Security & Engineering Practices](#15-security--engineering-practices)
16. [Testing](#16-testing)
17. [Future Roadmap](#17-future-roadmap)
18. [Contributing](#18-contributing)
19. [License](#19-license)
20. [Author & Contact](#20-author--contact)

---

## 1. Overview

HexaClicks Recruitment System is a full-stack web application that covers the complete lifecycle of a job application, from a candidate discovering an open role to HR recording a final hiring decision. It is a server-rendered Django project with a REST API alongside it, not just a dashboard.

**The problem.** In many small and mid-sized teams, hiring runs on email threads, shared inboxes and spreadsheets. Applications arrive in different shapes, CVs sit in attachments, nobody can say which stage a candidate is in, and candidates hear nothing for days. Comparing applicants for the same role means re-reading every CV.

**What this project does about it.**

- Candidates browse open roles with full job descriptions, apply through a validated form, receive a reference number instantly and can track progress without an account.
- Every application is stored in one place with its CV, status history and internal HR notes.
- Each applicant gets a **0-100 match score against the job they applied for**, with a visible breakdown, so HR can prioritise a long list. The score is rule-based and advisory; it never changes a status.
- HR works in a dashboard with search, filters, sorting, KPIs and notifications, updates statuses under enforced workflow rules and drafts emails to applicants from an in-app composer.
- Delivery is reported honestly: an email is only marked **sent** when a real SMTP backend accepted it.

> **Status:** prototype built for demonstration. All seeded candidate data is fictional. See [Security](#15-security--engineering-practices) for what is and is not production-hardened.

---

## 2. Project Objectives & Target Users

**Objectives**

- Give candidates one clear path: discover, apply, get a reference, track.
- Give HR one workspace to review, score, move and communicate with applicants.
- Keep decisions with people: automation prepares and ranks, humans decide.
- Make every outcome auditable through a status history with who and when.
- Fail safely: an email or notification failure never loses an application.

| User | What they do in the system |
|---|---|
| **Candidates** (no account) | Browse jobs, read descriptions, apply with a CV, track status by reference number |
| **HR staff / recruiters** (`is_staff` users) | Review applicants, read score breakdowns, update statuses, write internal notes, draft and send emails, open and close jobs |
| **Administrators** | Everything above plus Django admin (`/django-admin/`) for jobs, applications, notifications and users |
| **Integrators** | Use the REST API for submission, listing, status changes and tracking |

---

## 3. Technology Stack

<p>
  <img src="https://skillicons.dev/icons?i=python,django,sqlite,html,css,js,git&theme=light" alt="stack icons"/>
</p>

| Category | Technology | Used for |
|---|---|---|
| **Frontend** | Django templates, HTML5, CSS3 (custom design system), vanilla JavaScript | Server-rendered pages; `application.js` (form UX), `dashboard.js` (HR page behaviour), `compose.js` (live email preview) |
| **Backend** | Python, Django `>=5.0,<7.0` | Views, forms, ORM, admin, services layer |
| **Database** | SQLite (`db.sqlite3`) | Applications, jobs, status history, notifications, email records |
| **Authentication & Authorization** | Django sessions, `is_staff` flag, custom `hr_required` decorator, DRF `IsHRUser` | HR area and HR API endpoints |
| **API** | Django REST Framework `>=3.15` | JSON API, scoped throttling, Session and Basic authentication |
| **State management** | Server-side only (database + Django sessions) | No client-side state framework is used |
| **UI & styling** | Hand-written CSS, Poppins (Google Fonts), inline SVG icons, CSS conic-gradient score rings | Public site and HR app shell |
| **File handling** | Pillow `>=10.0`, Django `FileField` | CV uploads stored under `media/` |
| **External integration (optional)** | `requests` `>=2.31` | Optional AI wording help for emails, disabled unless an API key is set |
| **Configuration** | `python-dotenv` `>=1.0` | `.env` based settings |
| **Development tools** | Django test runner, `manage.py seed_demo`, Playwright script in `docs/capture_screenshots.py` | Testing, demo data, screenshots |
| **Deployment & infrastructure** | `config/wsgi.py`, secure-cookie settings when `DEBUG=False` | A WSGI entry point exists. No Dockerfile, CI pipeline or production server configuration is included |

---

## 4. Problems Addressed & Solutions

| Recruitment problem | How the system addresses it | Where |
|---|---|---|
| Fragmented applicant information across email and spreadsheets | One `CandidateApplication` record holds contact details, skills, introduction, CV, notes, score and history | Dashboard, detail page |
| Manual candidate tracking | Searchable, filterable, sortable application list with status KPIs | `/hr/` |
| Inefficient job posting management | Job model with description, responsibilities, requirements, skills; open or close with one click; full edit in Django admin | `/hr/jobs/`, `/django-admin/` |
| Disorganised pipeline | Six defined statuses with enforced transition rules and terminal states | `services.change_status` |
| No status visibility for candidates | Reference number (`HC-YYYY-NNNN`) and a public tracking page with a progress indicator | `/track/` |
| Time-consuming candidate evaluation | Transparent match score (skills 60 / experience 25 / qualification 15), matched and missing skills, sort and filter by score band | `recruitment/scoring.py` |
| Poor candidate communication | Email composer with templates, live preview, saved drafts and honest delivery status | `/hr/applications/<id>/email/` |
| Duplicate and junk submissions | One active application per email and position (database constraint), input validators, throttled API | `models.py`, `validators.py` |
| Missed new applications | Dashboard notifications for every new application, optional email to an HR address | `notifications/services.py` |
| Hard to see hiring load per role | Applications-by-role bars with average score, per-job applicant counts | Dashboard, `/hr/jobs/` |

---

## 5. Features & Functional Modules

### 5.1 Careers Portal & Jobs

- **Purpose:** public entry point for candidates.
- **Functionality:** landing page with open roles, searchable jobs list with team filter, job detail page (summary, description, responsibilities, requirements, key skills, quick facts).
- **Interaction:** candidates open a role and press *Apply*, which pre-selects the position in the form.
- **Role in the workflow:** feeds structured, role-specific applications into the pipeline. Only open jobs are shown and accepted.

### 5.2 Application Form & Submission

- **Purpose:** collect complete, valid applications.
- **Functionality:** personal details, position, experience, qualification, skills, introduction, optional cover letter and LinkedIn URL, CV upload (PDF, DOC, DOCX, max 2 MB, content-checked), explicit consent.
- **Interaction:** client-side hints in `application.js`; the server is the source of truth and re-validates everything.
- **Role in the workflow:** on success the system stores the record, assigns a reference, computes the match score, prepares the acknowledgement and notifies HR.

### 5.3 Application Tracking (candidate side)

- **Purpose:** transparency without accounts.
- **Functionality:** enter a reference to see position, current status and a five-stage progress indicator. HR notes and scores are never exposed.
- **Role in the workflow:** reduces "any update?" emails.

### 5.4 HR Dashboard & Analytics

- **Purpose:** daily working view for recruiters.
- **Functionality:** KPI cards per status, average match score, **Top matches** list, **applications by role** with average score, notifications panel, and an applications table with search, role, status, score-band and sort controls plus pagination.
- **Role in the workflow:** triage. HR sorts by score, opens the strongest candidates first, and monitors load per role.

### 5.5 Candidate Profile & Match Score

- **Purpose:** evaluate one applicant in one screen.
- **Functionality:** contact data, skills, introduction and cover letter, secure CV download, a **score card** with three criteria (skills, experience, qualification), matched and missing skills, and a *Recalculate* action after a job is edited.
- **How scoring works:** skills points = share of the job's required skills found in the candidate's skills or introduction; experience points scale with years against the job minimum; qualification points depend on level versus the job minimum. Total is 0-100. No personal attributes (name, gender, age, location) are used. The score is **advisory**.

### 5.6 Status Management & Pipeline

- **Purpose:** controlled progression.
- **Functionality:** `Received → Under Review → Shortlisted → Interview Scheduled → Hired`, with `Rejected` reachable from any non-final state. Moving backwards is blocked, *Hired* requires *Interview Scheduled*, and *Rejected*/*Hired* are final. Each change is recorded with timestamp, user and optional note.
- **Role in the workflow:** produces the audit trail and the candidate-visible status.

### 5.7 Email Composer & Acknowledgements

- **Purpose:** consistent, reviewable communication.
- **Functionality:** automatic acknowledgement on submission; per-applicant composer with templates (acknowledgement, shortlisted, interview invitation, application outcome, custom), editable subject and body, live preview, saved drafts, history, placeholder warning before sending, and optional AI wording help.
- **Delivery honesty:** with the default console backend, emails are printed and stored as **Draft (not delivered)**. Only an SMTP backend can produce **Sent**.
- **Safeguards:** AI output is validated (must keep the reference and name, must not introduce decision words HR did not write) and falls back to the original text on any problem.

### 5.8 Job Management

- **Purpose:** keep the careers site current.
- **Functionality:** list of roles with applicant counts and average match score, open or close toggle, link to filtered candidates, and edit or create via Django admin (descriptions and required skills drive both the public page and scoring).

### 5.9 Notifications

- **Purpose:** make sure HR sees new applications.
- **Functionality:** a dashboard notification is always created; an email to `HR_NOTIFICATION_EMAIL` is sent only if configured. Notification failures are recorded and never block the candidate.

### 5.10 Access Control & Administration

- **Purpose:** protect candidate data.
- **Functionality:** HR pages require an active `is_staff` user, anonymous users are redirected to login, non-staff users receive a 403 page, CVs are only served through a permission-checked view, and Django admin is available at `/django-admin/`.

---

## 6. System Architecture

The project is a **layered, server-rendered Django application** with a REST API that reuses the same service layer, so browser and API submissions follow identical business rules.

```mermaid
flowchart TB
    subgraph Clients
        C["Candidate browser"]
        H["HR browser"]
        X["API client (curl, scripts)"]
    end

    subgraph Presentation["Presentation layer"]
        T["Django templates + CSS + vanilla JS"]
        V["Views (recruitment/views.py)"]
        A["DRF API views (api_views.py)"]
    end

    subgraph Security["Authentication and authorization"]
        S["Sessions + is_staff"]
        D["hr_required decorator"]
        P["IsHRUser permission + throttles"]
    end

    subgraph Logic["Business logic"]
        SV["services.py: submit, duplicate check, reference, status rules"]
        SC["scoring.py: match score"]
        FV["forms.py / serializers.py / validators.py"]
        NS["notifications: services, composer, ai"]
    end

    subgraph Data["Persistence"]
        DB[("SQLite database")]
        MF[("media/ CV uploads")]
    end

    subgraph External["External services (optional)"]
        SMTP["SMTP server"]
        AI["AI wording API"]
    end

    C --> T --> V
    H --> T
    X --> A
    V --> D --> S
    A --> P
    V --> FV --> SV
    A --> FV
    SV --> SC
    SV --> NS
    SV --> DB
    V --> DB
    SV --> MF
    NS --> DB
    NS -.-> SMTP
    NS -.-> AI
```

**Data flow in one sentence:** the request is validated by shared validators, `services.submit_application` stores the record and status history in one transaction, then scoring, acknowledgement and HR notification run as independent steps whose failures are logged and recorded without undoing the stored application.

---

## 7. Recruitment Workflow

```mermaid
flowchart TD
    A["HR creates or opens a job (admin / Jobs page)"] --> B["Job appears on careers site"]
    B --> C["Candidate reads job and applies"]
    C --> D{"Form valid?"}
    D -- No --> C
    D -- Yes --> E{"Active application for same email + position?"}
    E -- Yes --> F["Rejected as duplicate, candidate told to track existing reference"]
    E -- No --> G["Store application, assign reference, log status Received"]
    G --> H["Compute match score vs job"]
    H --> I["Prepare acknowledgement email"]
    I --> J["Create HR notification"]
    J --> K["HR reviews dashboard, sorts by score"]
    K --> L["HR opens candidate profile"]
    L --> M{"HR decision"}
    M -- Needs review --> N["Under Review"]
    M -- Good fit --> O["Shortlisted"]
    M -- Not a fit --> R["Rejected (final)"]
    N --> O
    N --> R
    O --> P["Interview Scheduled"]
    O --> R
    P --> Q{"Interview outcome"}
    Q -- Selected --> S["Hired (final)"]
    Q -- Not selected --> R
    N -.-> W["HR may email applicant at any stage"]
    O -.-> W
    P -.-> W
```

> Interview *scheduling* itself (calendar, slots) is not implemented. The system records the status **Interview Scheduled** and HR can send an invitation email from the composer.

---

## 8. Detailed System Flowcharts

### 8.1 Job Creation & Publication

```mermaid
flowchart LR
    A["HR opens /django-admin/ Job or /hr/jobs/"] --> B["Create job: title, slug, team, location, type, description, responsibilities, requirements, required skills, min experience, min qualification"]
    B --> C{"is_active?"}
    C -- Yes --> D["Listed on / and /jobs/, selectable in application form"]
    C -- No --> E["Hidden, detail page returns 404, form rejects the position"]
    D --> F["Required skills and minimums drive match scoring"]
    D --> G["HR can Close or Reopen from /hr/jobs/"]
    G --> C
```

### 8.2 Candidate Application

```mermaid
sequenceDiagram
    actor Cand as Candidate
    participant Web as Django view
    participant Val as Form + validators
    participant Svc as services.submit_application
    participant DB as Database
    participant Sc as scoring
    participant Not as notifications

    Cand->>Web: POST /apply/ (form + CV)
    Web->>Val: validate fields, CV extension, size, magic bytes, consent
    Val-->>Web: errors or cleaned data
    Web->>Svc: submit_application(data, resume)
    Svc->>DB: duplicate check (email + position, active only)
    Svc->>DB: save application + StatusChange "received" (atomic)
    Svc->>Sc: apply_score(application)
    Svc->>Not: prepare + send acknowledgement
    Svc->>Not: create HR notification (+ optional email)
    Svc-->>Web: application
    Web-->>Cand: redirect to success page with reference
```

### 8.3 Applicant Review & Evaluation

```mermaid
flowchart TD
    A["HR opens dashboard"] --> B["Filter by role, status, score band; sort by score"]
    B --> C["Open candidate"]
    C --> D["Read score card: skills / experience / qualification"]
    D --> E["Check matched and missing skills"]
    E --> F["Read introduction, cover letter, download CV"]
    F --> G["Add internal notes"]
    G --> H{"Job requirements changed?"}
    H -- Yes --> I["Recalculate score"]
    H -- No --> J["Decide next status"]
    I --> J
```

### 8.4 Application Status Management

```mermaid
stateDiagram-v2
    [*] --> Received
    Received --> UnderReview
    Received --> Shortlisted
    UnderReview --> Shortlisted
    Shortlisted --> InterviewScheduled
    InterviewScheduled --> Hired
    Received --> Rejected
    UnderReview --> Rejected
    Shortlisted --> Rejected
    InterviewScheduled --> Rejected
    Hired --> [*]
    Rejected --> [*]
```

Rules enforced in `services.change_status`: forward moves only (stages may be skipped), *Rejected* from any non-final state, *Hired* only from *Interview Scheduled*, *Rejected* and *Hired* are final, and every change writes a `StatusChange` row.

### 8.5 Authentication & Authorization

```mermaid
flowchart TD
    A["Request to /hr/... "] --> B{"Authenticated?"}
    B -- No --> C["Redirect to /hr/login/"]
    C --> D["Submit credentials"]
    D --> E{"Valid?"}
    E -- No --> C
    E -- Yes --> F["Session created"]
    B -- Yes --> G{"is_active and is_staff?"}
    F --> G
    G -- No --> H["403 Access denied page"]
    G -- Yes --> I["HR view runs"]

    J["Request to /api/..."] --> K{"Endpoint public?"}
    K -- "POST applications, GET track" --> L["Allowed, throttled"]
    K -- No --> M{"Session or Basic auth + IsHRUser"}
    M -- No --> N["401 / 403 JSON"]
    M -- Yes --> O["API view runs"]
```

---

## 9. Database Design

```mermaid
erDiagram
    JOB {
        int id PK
        string title UK
        string slug UK
        string department
        string location
        string work_mode
        string job_type
        text description
        text responsibilities
        text requirements
        text required_skills
        int min_experience
        string min_qualification
        bool is_active
        datetime created_at
    }
    CANDIDATE_APPLICATION {
        int id PK
        string application_reference UK
        string full_name
        string email
        string phone
        string city
        string linkedin_url
        string position
        int experience
        string qualification
        text skills
        text introduction
        text cover_letter
        file resume
        bool consent_given
        datetime consent_at
        string application_status
        text hr_notes
        int match_score
        json score_breakdown
        string acknowledgement_status
        text acknowledgement_body
        datetime created_at
        datetime updated_at
    }
    STATUS_CHANGE {
        int id PK
        int application_id FK
        string from_status
        string to_status
        int changed_by_id FK
        string note
        datetime changed_at
    }
    NOTIFICATION {
        int id PK
        int application_id FK
        string message
        bool is_read
        string delivery_status
        text delivery_error
        datetime created_at
    }
    EMAIL_RECORD {
        int id PK
        int application_id FK
        string kind
        string subject
        text body
        string status
        string source
        text error
        datetime sent_at
        int created_by_id FK
        datetime created_at
    }
    USER {
        int id PK
        string username
        bool is_staff
    }

    CANDIDATE_APPLICATION ||--o{ STATUS_CHANGE : "has history"
    CANDIDATE_APPLICATION ||--o{ NOTIFICATION : "raises"
    CANDIDATE_APPLICATION ||--o{ EMAIL_RECORD : "has emails"
    USER |o--o{ STATUS_CHANGE : "changed_by"
    USER |o--o{ EMAIL_RECORD : "created_by"
    JOB ||..o{ CANDIDATE_APPLICATION : "position equals title (no FK)"
```

| Entity | Responsibility | Notes |
|---|---|---|
| `Job` | Open position with description and scoring inputs | Linked to applications by **title match**, not a foreign key. Six jobs are seeded by migration `0003_seed_jobs` |
| `CandidateApplication` | The applicant record and current state | Unique `application_reference`; partial unique constraint on `(email, position)` for non-final statuses; indexes on status, position and score |
| `StatusChange` | Audit trail of status moves | `changed_by` is nullable (system entries) |
| `Notification` | Dashboard notifications for HR | `delivery_status`: generated, sent, failed |
| `EmailRecord` | Emails HR drafted or sent from the composer | `sent` only when SMTP accepted the message |
| `User` | Django auth user | HR access is the `is_staff` flag |

The automatic acknowledgement is stored on the application itself (`acknowledgement_*` fields). Composer emails are stored as `EmailRecord` rows.

---

## 10. Application Screenshots & UI Showcase

> **Note on these screenshots.** The images below are the UI preview set supplied for this project. They show a monochrome design branded *TalentFlow* with `TF-` references and a slightly different feature layout than the current code (see the table at the end of this section). Everything in the text of this README describes the implemented v2 code. Replace the images with fresh captures of your running instance when convenient (`docs/capture_screenshots.py` is included for that).
>
> **Where to put the files:** save them in `docs/screenshots/preview/` using the file names below. This avoids overwriting the earlier captures already in `docs/screenshots/`.

### Candidate Portal

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/preview/01-careers.png" alt="Careers page"/><br/><b>Careers landing page.</b> Hero, open positions with team, location and type tags, and an <i>Apply now</i> action per role.</td>
    <td width="50%"><img src="docs/screenshots/preview/02-apply.png" alt="Application form"/><br/><b>Application form.</b> Role context in the header, contact and experience fields, introduction, CV upload and consent.</td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/preview/03-errors.png" alt="Validation errors"/><br/><b>Inline validation.</b> Per-field messages for a missing name, invalid email and phone and a too-short introduction.</td>
    <td><img src="docs/screenshots/preview/04-confirm.png" alt="Confirmation page"/><br/><b>Confirmation.</b> Reference number shown immediately with a short "what happens next" list.</td>
  </tr>
  <tr>
    <td colspan="2"><img src="docs/screenshots/preview/10-track.png" alt="Track application"/><br/><b>Application tracking.</b> Enter a reference number to see the role, current status badge and a stage progress bar.</td>
  </tr>
</table>

### HR Workspace

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/preview/05-login.png" alt="HR login"/><br/><b>HR sign in.</b> Staff-only entry to the HR area.</td>
    <td width="50%"><img src="docs/screenshots/preview/06-dashboard.png" alt="HR dashboard"/><br/><b>Recruitment dashboard.</b> Status KPIs, search and filters, an applications table with status badges and a notifications panel.</td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/preview/07-detail.png" alt="Application detail"/><br/><b>Candidate detail.</b> Candidate details, CV download, status update, private notes and status history.</td>
    <td><img src="docs/screenshots/preview/08-jobs.png" alt="Job management"/><br/><b>Job management.</b> Roles with department, open or closed state, applicant counts and actions.</td>
  </tr>
  <tr>
    <td colspan="2"><img src="docs/screenshots/preview/09-emails.png" alt="Email drafts"/><br/><b>Email drafts by stage.</b> Acknowledgement, shortlist, interview and outcome emails with draft, sent and failed states.</td>
  </tr>
</table>

### How the preview differs from the v2 code

| Preview screenshot shows | Implemented in v2 |
|---|---|
| Brand name *TalentFlow*, references `TF-2026-0012` | Brand *HexaClicks*, references `HC-YYYY-NNNN` |
| Black and white theme, top navigation plus dark sidebar | Green brand theme, single light sidebar app shell |
| CV limit "max 5 MB" | CV limit is **2 MB** (`RESUME_MAX_BYTES`) |
| *Reports* page in the sidebar | **No reports page** exists |
| Status label *Interviewed* | Status is **Interview Scheduled** |
| Separate *Email drafts* page listing all drafts | Emails are drafted **per applicant** in the composer (`/hr/applications/<id>/email/`) and listed on that applicant's page |
| Job table with an *Edit* button | Open or close from `/hr/jobs/`; full edit through `/django-admin/` |
| No scoring | Match score ring, breakdown, top matches, score filters (new in v2) |
| Role pages not shown | Public `/jobs/` list and `/jobs/<slug>/` description pages (new in v2) |

---

## 11. Project Structure

```text
hexaclicks-recruitment-system/
├── manage.py
├── requirements.txt
├── .env.example                  # environment template (copy to .env)
├── config/                       # Django project package
│   ├── settings.py               # env-driven settings, DRF config, security flags
│   ├── urls.py                   # /django-admin/ + recruitment URLs
│   └── wsgi.py
├── recruitment/                  # core domain app
│   ├── models.py                 # Job, CandidateApplication, StatusChange
│   ├── views.py                  # careers, jobs, apply, track, HR dashboard, detail, composer, jobs admin
│   ├── forms.py                  # ApplicationForm (dynamic position choices)
│   ├── validators.py             # name, phone, LinkedIn, position, CV (extension, size, magic bytes)
│   ├── services.py               # submit_application, duplicate check, reference, change_status
│   ├── scoring.py                # rule-based match score (60/25/15)
│   ├── queries.py                # shared filtering and sorting
│   ├── permissions.py            # IsHRUser (DRF)
│   ├── api_views.py, serializers.py, urls.py
│   ├── job_data.py               # default jobs used by migration and seed command
│   ├── templatetags/hc.py        # initials, score band and label helpers
│   ├── management/commands/seed_demo.py
│   └── migrations/               # 0001 initial, 0002 jobs and scoring, 0003 seed jobs
├── notifications/                # communication app
│   ├── models.py                 # Notification, EmailRecord
│   ├── services.py               # acknowledgement + HR notification
│   ├── composer.py               # email templates, drafts, send
│   ├── ai.py                     # optional AI wording (validated, falls back safely)
│   ├── context_processors.py     # unread count, HR phone
│   └── templates/notifications/  # acknowledgement.txt, hr_notification.txt
├── templates/                    # HTML templates (public site and HR shell)
├── static/
│   ├── css/style.css             # design system
│   ├── js/                       # application.js, dashboard.js, compose.js
│   └── images/hexaclicks-logo.png
├── tests/                        # test_applications, test_notifications, test_permissions, test_jobs_scoring
├── docs/                         # architecture.md, workflow.md, workflow.svg, screenshots/, capture_screenshots.py
└── media/                        # uploaded CVs (not served publicly)
```

| Path | Responsibility |
|---|---|
| `recruitment/services.py` | Single place for business rules; used by both HTML views and the API |
| `recruitment/scoring.py` | Explainable score; no I/O, easy to unit test |
| `notifications/composer.py` | Templates and honest send logic for HR emails |
| `templates/base_hr.html` | HR app shell (sidebar, mobile menu) |
| `recruitment/job_data.py` | Seed content for the default jobs |

---

## 12. Installation & Setup

### Prerequisites

- Python 3.10 or newer (Django 5 requires 3.10+)
- `pip` and `venv`
- Git

### Steps

```bash
# 1. Clone (replace with your repository URL)
git clone https://github.com/<your-username>/hexaclicks-recruitment-system.git
cd hexaclicks-recruitment-system

# 2. Virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Dependencies
pip install -r requirements.txt

# 4. Environment
cp .env.example .env               # Windows: copy .env.example .env
# edit .env (see Configuration)

# 5. Database
python manage.py migrate           # creates tables and seeds six jobs

# 6. HR account (choose one)
python manage.py createsuperuser   # superusers are staff, so they can use the HR area
# or load demo data and a demo HR user named "hr":
HR_DEMO_PASSWORD="choose-a-password" python manage.py seed_demo

# 7. Run
python manage.py runserver
```

There is a single Django process: the same server renders the pages and serves the API. No separate frontend build step exists.

### Access

| URL | Purpose |
|---|---|
| `http://127.0.0.1:8000/` | Careers site |
| `http://127.0.0.1:8000/jobs/` | Open jobs |
| `http://127.0.0.1:8000/track/` | Track an application |
| `http://127.0.0.1:8000/hr/login/` | HR sign in |
| `http://127.0.0.1:8000/django-admin/` | Django admin |

With the default console email backend, outgoing emails appear in the terminal running `runserver` and are labelled **Draft (not delivered)** in the interface.

---

## 13. Configuration

Settings are read from environment variables (`.env` is loaded by `python-dotenv`).

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_DEBUG` | `True` | Debug mode. When `False`, `DJANGO_SECRET_KEY` is mandatory and secure-cookie flags are enabled |
| `DJANGO_SECRET_KEY` | none (dev key only if `DEBUG=True`) | Django secret key |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated hosts |
| `SITE_URL` | `http://127.0.0.1:8000` | Used to build links in emails |
| `EMAIL_BACKEND` | console backend | Use `django.core.mail.backends.smtp.EmailBackend` for real delivery |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` | empty / `587` / `True` | SMTP settings |
| `DEFAULT_FROM_EMAIL` | `HexaClicks Recruitment <recruitment@localhost.invalid>` | Sender address |
| `HR_NOTIFICATION_EMAIL` | empty | If set, HR also receives an email for each new application |
| `HR_PHONE` | set in `settings.py` | General HR contact number shown on the portal |
| `GROQ_API_KEY` | empty | Enables optional AI wording help in the email composer. Without it the button is hidden and templates are used |
| `GROQ_MODEL` | set in `settings.py` | Model identifier for that optional integration |
| `HR_DEMO_PASSWORD` | random | Password for the demo user created by `seed_demo` |

Never commit `.env`. Delivery status is `sent` only when the configured backend name contains `smtp`.

---

## 14. API Reference

Base path: `/api/`. JSON responses. Authentication for protected endpoints: Django session or HTTP Basic (use HTTPS in production). HR endpoints require an active `is_staff` user.

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| `POST` | `/api/applications/` | Submit an application (JSON or multipart with CV) | Public, throttled 30/hour |
| `GET` | `/api/applications/` | List applications; filters `?q=`, `?position=`, `?status=` | HR |
| `GET` | `/api/applications/<id>/` | Full detail with status history and notifications | HR |
| `PATCH` | `/api/applications/<id>/status/` | Change status (`status`, optional `note`) | HR |
| `POST` | `/api/applications/<id>/acknowledgement/` | Prepare (and optionally send) the acknowledgement (`send`, `use_ai`) | HR |
| `GET` | `/api/applications/track/<reference>/` | Public tracking data | Public, throttled 60/hour |
| `GET` | `/api/notifications/` | Latest 50 notifications; `?unread=1` | HR |

**Submit an application**

```bash
curl -X POST http://127.0.0.1:8000/api/applications/ \
  -F full_name="Ayesha Khan" -F email="ayesha@example.com" -F phone="+92 300 1234567" \
  -F city="Lahore" -F position="Python / Django Developer" -F experience=4 \
  -F qualification=bachelors -F skills="Python, Django, REST APIs" \
  -F introduction="Backend developer with four years of experience in Django and REST APIs." \
  -F consent=true -F resume=@cv.pdf
```

Success (`201`):

```json
{
  "application_reference": "HC-2026-0001",
  "acknowledgement_status": "draft",
  "message": "Your application has been received."
}
```

A duplicate active application for the same email and position returns a conflict error. Invalid status transitions return `400` with `{"detail": "..."}`.

**Change status**

```bash
curl -u hr:password -X PATCH http://127.0.0.1:8000/api/applications/1/status/ \
  -H "Content-Type: application/json" \
  -d '{"status": "shortlisted", "note": "Strong Django background"}'
```

Valid status values: `received`, `under_review`, `shortlisted`, `interview_scheduled`, `rejected`, `hired`.

> The job list, match score and email composer are available through the HTML interface. Scores appear in the list and detail API payloads (`match_score`, `score_breakdown`); there are no dedicated job or composer endpoints.

---

## 15. Security & Engineering Practices

### Implemented

| Area | Practice |
|---|---|
| Authentication | Django session login for HR; inactive and non-staff users are blocked |
| Authorization | `hr_required` decorator on every HR view; `IsHRUser` on HR API endpoints; non-staff receive 403 |
| Input validation | Shared validators for name, phone, LinkedIn URL, position (must be an open job), length limits, consent required |
| File upload safety | Extension allow-list (PDF, DOC, DOCX), 2 MB limit, file signature (magic bytes) check, CVs stored outside static serving and downloaded only through a permission-checked view |
| Data integrity | Atomic save of application plus first status entry; partial unique constraint prevents duplicate active applications |
| Error handling | Email, notification and scoring failures are logged and recorded, never surfaced as lost applications |
| Honest delivery state | `sent` is recorded only for real SMTP acceptance |
| Privacy | HR notes and match scores are not exposed on candidate pages or the public tracking endpoint |
| API protection | Scoped throttling on public endpoints (`apply` 30/h, `track` 60/h), CSRF on HTML forms |
| Secrets | Configuration from environment; refuses to start with `DEBUG=False` and no secret key; secure cookies and `nosniff` when not in debug |
| Modularity | Business rules in `services.py` and `scoring.py`, shared by views and API |
| Testing | 42 automated tests (see below) |

### Recommended before production

- Replace SQLite with PostgreSQL and add backups.
- Serve static and media files through a proper web server or object storage; add a deployment configuration (WSGI server, HTTPS, HSTS).
- Add rate limiting and lockout on the HR login form.
- Add virus scanning for uploaded CVs.
- Move API auth to token-based or session-only (disable Basic auth) and add audit logging beyond status changes.
- Add role separation (for example recruiter versus admin) and data-retention or deletion tooling for candidate data.
- Add CI to run the test suite on every commit.

---

## 16. Testing

```bash
python manage.py test
```

42 tests cover application submission and validation, duplicate handling, CV validation, status transition rules, notification and email behaviour (including honest delivery status), HR and API permissions, job pages, scoring and the email composer.

---

## 17. Future Roadmap

These are **planned enhancements**, not existing features.

| Area | Idea |
|---|---|
| Resume intelligence | Resume parsing and automatic skill extraction to pre-fill and enrich scoring |
| Matching | Semantic matching beyond keyword rules, with the same explainability |
| Interview management | Slot proposals, calendar invitations and reminders |
| Communication | Automatic status emails (opt-in), templates managed in the UI |
| Analytics | Time-to-hire, funnel conversion, source tracking, exportable reports |
| Access control | Granular roles and per-job hiring-team permissions |
| Job management | Edit jobs in the HR UI instead of Django admin; foreign key between applications and jobs |
| Platform | PostgreSQL, Docker, CI/CD, background task queue for emails |
| Compliance | Retention policies, candidate data export and deletion |

---

## 18. Contributing

1. Fork the repository and create a feature branch.
2. Keep business rules in `services.py` or `scoring.py`, not in views.
3. Add or update tests for any behaviour change and run `python manage.py test`.
4. Do not commit `.env`, `db.sqlite3` or the `media/` folder.
5. Open a pull request describing the change and how it was tested.

---

## 19. License

No license file is currently included in the repository. Add a `LICENSE` file (for example MIT) before publishing publicly, and update this section accordingly.

---

## 20. Author & Contact

**Abdullah Imran** , AI/ML Engineer, Lahore, Pakistan

- Email: abdullahmran96@gmail.com
- LinkedIn: [linkedin.com/in/abdullah-imran-211658230](https://linkedin.com/in/abdullah-imran-211658230)
- GitHub: [github.com/abdullahmran-101](https://github.com/abdullahmran-101)
