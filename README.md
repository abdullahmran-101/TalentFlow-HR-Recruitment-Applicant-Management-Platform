<div align="center">

<img src="static/images/talentflow-mark.svg" width="84" alt="TalentFlow logo"/>

# TalentFlow

### HR Recruitment & Applicant Management Platform

**Simplify Hiring. Discover Better Talent.**

A Django platform with a public homepage and careers site for candidates, and a protected HR workspace with a drag-and-drop pipeline, explainable candidate scoring, job management, analytics and an email composer.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.x%20%7C%206.x-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django%20REST%20Framework-3.15%2B-A30000)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/tests-65%20passing-3e9d2c)
![Status](https://img.shields.io/badge/status-prototype-orange)

<img src="docs/screenshots/01-homepage.png" alt="TalentFlow homepage" width="100%"/>

</div>

---

## Table of Contents

1. [Overview](#1-overview)
2. [Objectives & Target Users](#2-objectives--target-users)
3. [Technology Stack](#3-technology-stack)
4. [Problems Addressed & Solutions](#4-problems-addressed--solutions)
5. [Features & Modules](#5-features--modules)
6. [System Architecture](#6-system-architecture)
7. [Recruitment Workflow](#7-recruitment-workflow)
8. [Detailed Flowcharts](#8-detailed-flowcharts)
9. [Database Design](#9-database-design)
10. [Screenshots & UI Showcase](#10-screenshots--ui-showcase)
11. [Design System](#11-design-system)
12. [Project Structure](#12-project-structure)
13. [Installation & Setup](#13-installation--setup)
14. [Configuration](#14-configuration)
15. [Routes & API Reference](#15-routes--api-reference)
16. [Security & Engineering Practices](#16-security--engineering-practices)
17. [Testing & Verification](#17-testing--verification)
18. [Known Limitations](#18-known-limitations)
19. [Roadmap](#19-roadmap)
20. [Contributing](#20-contributing)
21. [License](#21-license)
22. [Author & Contact](#22-author--contact)

---

## 1. Overview

TalentFlow covers the full life of a job application, from a candidate finding an open role to HR recording the final decision. It is a server-rendered Django project with a REST API beside it, so browser and API submissions follow the same business rules.

**The problem.** In many small and mid-sized teams, hiring runs on email threads, shared inboxes and spreadsheets. CVs sit in attachments, nobody can say which stage a candidate is in, candidates hear nothing for days, and comparing applicants for one role means re-reading every CV.

**What TalentFlow does about it**

- **Candidates** browse open roles, apply through a validated form, get a reference number instantly (`TF-YYYY-NNNN`) and track progress without an account.
- **HR** works in one workspace: dashboard, candidate list, six-stage pipeline board, jobs, analytics and global search.
- Every application has a **0-100 match score** against the job applied for, with a visible breakdown. The score is rule-based and advisory; it never changes a status.
- Every stage change is recorded with who and when, and feeds a per-candidate **activity timeline**.
- Delivery is reported honestly: an email is marked **Sent** only when a real SMTP backend accepted it.

> **Status:** prototype built for demonstration. All seeded and screenshot data is fictional. See [Known Limitations](#18-known-limitations) and [Security](#16-security--engineering-practices) for what is and is not production-hardened.

---

## 2. Objectives & Target Users

**Objectives**

- Give candidates one clear path: discover, apply, get a reference, track.
- Give HR one workspace to review, score, move and communicate with applicants.
- Keep decisions with people: automation prepares and ranks, humans decide.
- Make every outcome auditable through a status history.
- Fail safely: an email or notification failure never loses an application.
- Never present invented numbers: every analytics figure is computed from stored records.

| User | What they do |
|---|---|
| **Candidates** (no account) | Browse jobs, apply with a CV, track status by reference number |
| **HR staff** (`is_staff` users) | Create and close jobs, review applicants, move them through the pipeline, write notes, email applicants, read analytics |
| **Administrators** | Everything above, plus Django admin (`/django-admin/`) for users and raw data |
| **Integrators** | Use the REST API for submission, listing, status changes and tracking |

---

## 3. Technology Stack

<p>
  <img src="https://skillicons.dev/icons?i=python,django,sqlite,html,css,js,git&theme=light" alt="stack icons"/>
</p>

| Category | Technology | Used for |
|---|---|---|
| **Frontend** | Django templates, HTML5, CSS3 (custom design system), vanilla JavaScript | Server-rendered pages. `app.js` (toasts, confirm dialogs, sidebar, kanban drag and drop), `application.js` (form hints), `compose.js` (email preview) |
| **Backend** | Python, Django `>=5.0,<7.0` | Views, forms, ORM, admin, service layer |
| **Database** | SQLite (`db.sqlite3`) | Applications, jobs, status history, notifications, email records |
| **Auth** | Django sessions, `is_staff`, `hr_required` decorator, DRF `IsHRUser` | HR area and HR API endpoints |
| **API** | Django REST Framework `>=3.15` | JSON API, scoped throttling, Session and Basic auth |
| **Charts** | Pure CSS and inline SVG, rendered server-side | Trend bars, stage donut, funnel. No chart library, no client-side data fetching |
| **UI & styling** | Hand-written CSS, self-hosted Manrope, Silkscreen and Space Mono (SIL OFL) | Public site and HR app shell |
| **Files** | Pillow `>=10.0`, Django `FileField` | CV uploads stored under `media/` |
| **Optional integration** | `requests` `>=2.31` | AI wording help for emails, disabled unless a key is set |
| **Configuration** | `python-dotenv` `>=1.0` | `.env` based settings |
| **Dev tools** | Django test runner, `manage.py seed_demo`, Playwright script `docs/capture_screenshots.py` | Testing, demo data, screenshots |
| **Deployment** | `config/wsgi.py`, secure-cookie settings when `DEBUG=False` | A WSGI entry point exists. No Dockerfile, CI pipeline or production server config is included |

There is no Node build step. One Django process serves pages, static files (in development) and the API.

---

## 4. Problems Addressed & Solutions

| Recruitment problem | How TalentFlow addresses it | Where |
|---|---|---|
| Fragmented applicant information | One `CandidateApplication` record holds contact data, skills, CV, notes, score and history | Candidates, detail page |
| Manual candidate tracking | Searchable, filterable, sortable candidate list with stage badges | `/hr/candidates/` |
| Unclear pipeline | Six stages, forward-only rules, terminal states, drag-and-drop board | `/hr/pipeline/` |
| Slow job posting | Create, edit, publish and close jobs inside the app | `/hr/jobs/` |
| No status visibility for candidates | Reference number and a public tracking page with progress indicator | `/track/` |
| Time-consuming evaluation | Transparent match score (skills 60 / experience 25 / qualification 15) with matched and missing skills | `recruitment/scoring.py` |
| Poor candidate communication | Email composer with templates, live preview, drafts and honest delivery status | `/hr/applications/<id>/email/` |
| Duplicate and junk submissions | One active application per email and position (database constraint), validators, throttled API | `models.py`, `validators.py` |
| Missed new applications | Dashboard notifications, optional HR notification email | `notifications/services.py` |
| No hiring insight | Trend, stage distribution, funnel conversion, job performance, days to selection | `/hr/analytics/` |
| Hard to find anything | Global search over candidates and jobs | `/hr/search/` |

---

## 5. Features & Modules

### 5.1 Public homepage & careers site
- **Homepage** (`/`): hero, platform overview, features, how it works, product tour with real screenshots, why TalentFlow, final call to action, contact and footer.
- **Get started** (`/get-started/`): sends hiring teams to sign-in and candidates to the jobs list.
- **Careers** (`/careers/`) and **Jobs** (`/jobs/`): open roles, search, team filter, full job pages with responsibilities, requirements and skills. Only open jobs are shown and accepted.

### 5.2 Application form & submission
Personal details, position, experience, qualification, skills, introduction, optional cover letter and LinkedIn URL, CV upload (PDF, DOC, DOCX, max 2 MB, content-checked) and explicit consent. Client hints in `application.js`; the server re-validates everything. On success the system stores the record, assigns a reference, computes the score, prepares the acknowledgement and notifies HR.

### 5.3 Application tracking (candidate side)
Enter a reference to see position, current status and a progress indicator. HR notes and scores are never exposed. Old `HC-` references from earlier versions still resolve.

### 5.4 HR dashboard
Welcome line, six KPI tiles (total jobs, active vacancies, applicants, shortlisted, interviews, selected), 30-day application trend, stage donut, top matches, recent activity, hiring insights, latest applicants, applications by role and notifications.

### 5.5 Candidates
Search by name, email or reference; filter by role, stage and score band; sort by newest, oldest, score or name; paginated. Old dashboard filter links redirect here.

### 5.6 Pipeline board
Six columns: **Applied, Under Review, Shortlisted, Interview, Selected, Rejected**. Drag a card to another column or use the keyboard-accessible **Move to** menu. The server enforces the rules; an illegal move is refused and the card snaps back with an error toast. Rejecting asks for confirmation because it is final.

### 5.7 Candidate profile
Score ring with a skills, experience and qualification breakdown, matched and missing skills, contact data, secure CV download, stage buttons with an optional note, recruiter notes, email history and an **activity timeline** (submission, consent, acknowledgement, every move, every email).

### 5.8 Job management
Cards with applicant count and average match, search, status and team filters, sorting and pagination. Create and edit jobs in the app (validated: unique title, at least one skill). Publish or close with confirmation. A job detail page shows the pipeline for that role and its top candidates. The title is locked once candidates have applied, because applications reference a job by title.

### 5.9 Analytics
Range selector (7, 30, 90 days), KPIs, application trend, stage distribution, candidate conversion funnel (furthest stage ever reached, so skipped stages still count), match score quality, insights written from the numbers, and a job performance table.

### 5.10 Email composer & acknowledgements
Automatic acknowledgement on submission. Per-applicant composer with templates (acknowledgement, shortlisted, interview invitation, outcome, custom), editable subject and body, live preview, saved drafts, history, a placeholder warning before sending and optional AI wording help. With the default console backend emails are stored as **Draft (not delivered)**; only an SMTP backend can produce **Sent**. AI output is validated and falls back to the original text on any problem.

### 5.11 Notifications, search & UX
Dashboard notifications for every new application (plus an optional email). Global search (press `/`). Toast messages, confirmation dialogs, empty and error states, collapsible sidebar, mobile drawer, branded 403/404/500 pages and reduced-motion support.

### 5.12 Access control
HR pages require an active `is_staff` user. Anonymous users are redirected to login, non-staff receive a 403 page, CVs are served only through a permission-checked view. **There is deliberately no public HR sign-up**, because staff accounts can see every candidate. Administrators create accounts with `createsuperuser` or `/django-admin/`.

---

## 6. System Architecture

A **layered, server-rendered Django application** with a REST API that reuses the same service layer.

```mermaid
flowchart TB
    subgraph Clients
        C["Candidate browser"]
        H["HR browser"]
        X["API client"]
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
        SV["services.py: submit, duplicates, reference, stage rules"]
        SC["scoring.py: match score"]
        AN["analytics.py: read-only metrics"]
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
    V --> AN --> DB
    SV --> SC
    SV --> NS
    SV --> DB
    V --> DB
    SV --> MF
    NS --> DB
    NS -.-> SMTP
    NS -.-> AI
```

**Data flow in one sentence:** the request is validated by shared validators, `services.submit_application` stores the record and its first status entry in one transaction, then scoring, acknowledgement and HR notification run as independent steps whose failures are logged and recorded without undoing the stored application.

---

## 7. Recruitment Workflow

<div align="center">
<img src="docs/screenshots/workflow-diagram.png" alt="TalentFlow workflow diagram" width="90%"/>
</div>

```mermaid
flowchart TD
    A["HR creates a job in /hr/jobs/new/"] --> B["Job appears on careers site"]
    B --> C["Candidate reads job and applies"]
    C --> D{"Form valid?"}
    D -- No --> C
    D -- Yes --> E{"Active application for same email + position?"}
    E -- Yes --> F["Blocked as duplicate, candidate told to track existing reference"]
    E -- No --> G["Store application, assign TF- reference, log stage Applied"]
    G --> H["Compute match score vs job"]
    H --> I["Prepare acknowledgement email"]
    I --> J["Create HR notification"]
    J --> K["HR reviews candidates, sorts by score"]
    K --> L["HR opens candidate profile or pipeline board"]
    L --> M{"HR decision"}
    M -- Needs review --> N["Under Review"]
    M -- Good fit --> O["Shortlisted"]
    M -- Not a fit --> R["Rejected (final)"]
    N --> O
    N --> R
    O --> P["Interview"]
    O --> R
    P --> Q{"Interview outcome"}
    Q -- Selected --> S["Selected (final)"]
    Q -- Not selected --> R
    N -.-> W["HR may email applicant at any stage"]
    O -.-> W
    P -.-> W
```

> Interview *scheduling* (calendar, slots) is not implemented. The system records the **Interview** stage and HR can send an invitation from the composer.

---

## 8. Detailed Flowcharts

### 8.1 Job creation & publication

```mermaid
flowchart LR
    A["HR opens /hr/jobs/new/"] --> B["Fill title, team, location, type, description, responsibilities, requirements, skills, minimums"]
    B --> V{"Valid? unique title, at least one skill"}
    V -- No --> B
    V -- Yes --> C{"Publish on careers site?"}
    C -- Yes --> D["Listed on /careers/ and /jobs/, selectable in application form"]
    C -- No --> E["Saved as closed: hidden, public page returns 404"]
    D --> F["Required skills and minimums drive match scoring"]
    D --> G["HR can Close or Publish later, with confirmation"]
    G --> C
```

### 8.2 Candidate application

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
    Web-->>Cand: redirect to success page with TF- reference
```

### 8.3 Applicant review & evaluation

```mermaid
flowchart TD
    A["HR opens dashboard or Candidates"] --> B["Filter by role, stage, score band; sort by score"]
    B --> C["Open candidate"]
    C --> D["Read score card: skills / experience / qualification"]
    D --> E["Check matched and missing skills"]
    E --> F["Read introduction, cover letter, download CV"]
    F --> G["Write recruiter notes"]
    G --> H{"Job requirements changed?"}
    H -- Yes --> I["Recalculate score"]
    H -- No --> J["Move to next stage"]
    I --> J
```

### 8.4 Stage management

```mermaid
stateDiagram-v2
    [*] --> Applied
    Applied --> UnderReview
    Applied --> Shortlisted
    UnderReview --> Shortlisted
    Shortlisted --> Interview
    Interview --> Selected
    Applied --> Rejected
    UnderReview --> Rejected
    Shortlisted --> Rejected
    Interview --> Rejected
    Selected --> [*]
    Rejected --> [*]
```

Rules enforced in `services.change_status` and mirrored by `services.allowed_next` (which feeds the pipeline menus): forward moves only (stages may be skipped), *Rejected* from any non-final stage, *Selected* only from *Interview*, *Rejected* and *Selected* are final, and every change writes a `StatusChange` row. The database values are unchanged (`received`, `under_review`, `shortlisted`, `interview_scheduled`, `hired`, `rejected`); only the labels were renamed.

### 8.5 Authentication & authorization

```mermaid
flowchart TD
    A["Request to /hr/..."] --> B{"Authenticated?"}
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
        string summary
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
| `CandidateApplication` | The applicant record and current stage | Unique `application_reference`; partial unique constraint on `(email, position)` for non-final stages; indexes on status, position and score |
| `StatusChange` | Audit trail | `changed_by` is nullable (system entries). Also powers the timeline, the funnel and days-to-selection |
| `Notification` | Dashboard notifications for HR | `delivery_status`: generated, sent, failed |
| `EmailRecord` | Emails HR drafted or sent | `sent` only when SMTP accepted the message |
| `User` | Django auth user | HR access is the `is_staff` flag |

**Migrations:** `0001` initial, `0002` jobs and scoring, `0003` seed jobs, `0004` stage labels, `0005` rebrand of stored job text. Run `python manage.py migrate` after updating.

---

## 10. Screenshots & UI Showcase

> All screenshots use **fictional demo data**. Regenerate them from a seeded local instance with `docs/capture_screenshots.py`.

### Candidate portal

<table>
  <tr>
    <td width="50%">
      <img src="docs/screenshots/01-homepage.png" alt="Homepage"/>
      <br/><b>01. Homepage</b>
      <br/>Pixel-type hero, platform overview, features, how it works, product tour and call to action.
    </td>
    <td width="50%">
      <img src="docs/screenshots/02-careers.png" alt="Careers"/>
      <br/><b>02. Careers</b>
      <br/>Open positions with team, location, type and experience at a glance.
    </td>
  </tr>
  <tr>
    <td>
      <img src="docs/screenshots/03-jobs.png" alt="Open jobs"/>
      <br/><b>03. Open jobs</b>
      <br/>Searchable job list with team filter and direct Apply buttons.
    </td>
    <td>
      <img src="docs/screenshots/04-apply.png" alt="Application form"/>
      <br/><b>04. Application form</b>
      <br/>Structured form with validation, CV upload and explicit consent.
    </td>
  </tr>
  <tr>
    <td>
      <img src="docs/screenshots/05-track-application.png" alt="Track application"/>
      <br/><b>05. Track application</b>
      <br/>Candidates check their stage with a reference number. No account needed.
    </td>
    <td>
      <img src="docs/screenshots/06-mobile-home.png" alt="Mobile homepage" width="260"/>
      <br/><b>06. Mobile homepage</b>
      <br/>Responsive layout with a mobile menu.
    </td>
  </tr>
</table>

### HR workspace

<table>
  <tr>
    <td width="50%">
      <img src="docs/screenshots/07-hr-dashboard.png" alt="HR dashboard"/>
      <br/><b>07. HR dashboard</b>
      <br/>KPIs, 30-day trend, stage donut, top matches, activity and insights.
    </td>
    <td width="50%">
      <img src="docs/screenshots/08-candidates.png" alt="Candidates"/>
      <br/><b>08. Candidates</b>
      <br/>Search, stage, role and score filters, sorting, pagination and score rings.
    </td>
  </tr>
  <tr>
    <td>
      <img src="docs/screenshots/09-pipeline-board.png" alt="Pipeline board"/>
      <br/><b>09. Pipeline board</b>
      <br/>Drag-and-drop stages from Applied to Selected, with enforced rules.
    </td>
    <td>
      <img src="docs/screenshots/10-jobs-management.png" alt="Jobs management"/>
      <br/><b>10. Jobs management</b>
      <br/>Job cards with applicant counts, average match, filters and publish or close.
    </td>
  </tr>
  <tr>
    <td>
      <img src="docs/screenshots/11-job-performance.png" alt="Job performance"/>
      <br/><b>11. Job performance</b>
      <br/>Per-role pipeline and top candidates.
    </td>
    <td>
      <img src="docs/screenshots/12-job-edit.png" alt="Job editing"/>
      <br/><b>12. Job editing</b>
      <br/>Create and edit postings in the app with validation.
    </td>
  </tr>
  <tr>
    <td>
      <img src="docs/screenshots/13-analytics.png" alt="Analytics"/>
      <br/><b>13. Analytics</b>
      <br/>Trend, stage distribution, conversion funnel and job performance table.
    </td>
    <td>
      <img src="docs/screenshots/14-candidate-detail.png" alt="Candidate detail"/>
      <br/><b>14. Candidate detail</b>
      <br/>Explainable score, stage buttons, notes and activity timeline.
    </td>
  </tr>
  <tr>
    <td colspan="2">
      <img src="docs/screenshots/15-email-composer.png" alt="Email composer"/>
      <br/><b>15. Email composer</b>
      <br/>Templates, editable text, live preview, saved drafts and honest delivery status.
    </td>
  </tr>
</table>

---

## 11. Design System

| Token | Value | Use |
|---|---|---|
| Warm off-white | `#F8F7F4` | Page background |
| Soft ivory | `#F4F0E9` | Sidebar, soft surfaces |
| Beige | `#E9E1D3` | Interview badge, accents |
| Lavender | `#B8A9F5` | Gradient start, interactive accents |
| Sky blue | `#91DDF3` | Gradient end, Applied stage |
| Soft cyan | `#A4EAF1` | Highlights |
| Charcoal | `#171717` | Text, primary pill buttons |
| Navy | `#172B45` | Selected stage, links |
| Muted grey | `#777777` | Decorative muted elements (body muted text uses a darker `#5C5C5C` for contrast) |

**Typography:** Silkscreen for pixel display headings (used selectively), Manrope for the interface, Space Mono for small labels. Fonts live in `static/fonts/` (SIL Open Font License), so no CDN is needed.

**Components:** black pill buttons, rounded white cards, soft pastel stage badges, score rings, CSS bar and donut charts, toasts, modal confirmations, skeleton and empty states. Tokens are at the top of `static/css/style.css`; the logo is `static/images/talentflow-mark.svg`.

---

## 12. Project Structure

```text
talentflow-hr-recruitment-platform/
├── manage.py
├── requirements.txt
├── .env.example                  # environment template (copy to .env)
├── config/                       # Django project package (settings, urls, wsgi)
├── recruitment/                  # core domain app
│   ├── models.py                 # Job, CandidateApplication, StatusChange
│   ├── views.py                  # homepage, careers, jobs, apply, track, HR pages
│   ├── forms.py                  # ApplicationForm, JobForm
│   ├── validators.py             # name, phone, LinkedIn, position, CV checks
│   ├── services.py               # submit_application, change_status, allowed_next
│   ├── scoring.py                # rule-based match score (60/25/15)
│   ├── analytics.py              # read-only metrics: KPIs, trend, funnel, timeline
│   ├── queries.py                # shared filtering and sorting
│   ├── permissions.py            # IsHRUser (DRF)
│   ├── api_views.py, serializers.py, urls.py
│   ├── job_data.py               # default jobs used by migration and seed command
│   ├── templatetags/tf.py        # initials, score band, stage colours, donut helper
│   ├── management/commands/seed_demo.py
│   └── migrations/               # 0001 to 0005
├── notifications/                # communication app
│   ├── models.py                 # Notification, EmailRecord
│   ├── services.py               # acknowledgement + HR notification
│   ├── composer.py               # email templates, drafts, send
│   ├── ai.py                     # optional AI wording (validated, safe fallback)
│   ├── context_processors.py     # unread count, HR phone, brand
│   └── templates/notifications/  # acknowledgement.txt, hr_notification.txt
├── templates/                    # base.html, base_hr.html, home.html, hr_*.html, partials
├── static/
│   ├── css/style.css             # design system
│   ├── js/                       # app.js, application.js, compose.js
│   ├── fonts/                    # Manrope, Silkscreen, Space Mono (woff2)
│   └── images/                   # talentflow-mark.svg, showcase/ (homepage tour)
├── tests/                        # applications, notifications, permissions, jobs and scoring, talentflow
├── docs/                         # architecture.md, workflow.md, screenshots/, capture_screenshots.py, test_results.txt
└── media/                        # uploaded CVs (not served publicly)
```

| Path | Responsibility |
|---|---|
| `recruitment/services.py` | Single home for business rules; used by HTML views and the API |
| `recruitment/analytics.py` | All dashboard and analytics numbers, computed from stored records |
| `recruitment/scoring.py` | Explainable score; no I/O, easy to unit test |
| `notifications/composer.py` | Email templates and honest send logic |
| `templates/base_hr.html` | HR app shell (collapsible sidebar, search, mobile drawer) |

---

## 13. Installation & Setup

### Prerequisites
- Python 3.10 or newer
- `pip` and `venv`
- Git

### Steps

```bash
# 1. Clone (replace with your repository URL)
git clone https://github.com/abdullahmran-101/talentflow-hr-recruitment-platform.git
cd talentflow-hr-recruitment-platform

# 2. Virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Dependencies
pip install -r requirements.txt

# 4. Environment
cp .env.example .env               # Windows: copy .env.example .env

# 5. Database (creates tables and seeds six jobs)
python manage.py migrate

# 6. HR account (choose one)
python manage.py createsuperuser   # superusers are staff, so they can use the HR area
# or load demo data and a demo HR user named "hr":
HR_DEMO_PASSWORD="choose-a-password" python manage.py seed_demo

# 7. Run
python manage.py runserver
```

### Access

| URL | Purpose |
|---|---|
| `http://127.0.0.1:8000/` | Homepage |
| `http://127.0.0.1:8000/careers/` and `/jobs/` | Careers site and open jobs |
| `http://127.0.0.1:8000/track/` | Track an application |
| `http://127.0.0.1:8000/hr/login/` | HR sign in |
| `http://127.0.0.1:8000/hr/` | HR workspace |
| `http://127.0.0.1:8000/django-admin/` | Django admin |

With the default console email backend, emails print in the `runserver` terminal and are labelled **Draft (not delivered)** in the interface.

### Upgrading from the HexaClicks version
Run `python manage.py migrate`. It renames stage labels (values are unchanged) and updates stored job text. Existing `HC-` references keep working for tracking; new ones are `TF-`.

---

## 14. Configuration

Settings come from environment variables (`.env` is loaded by `python-dotenv`). See `.env.example`.

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_DEBUG` | `True` | Debug mode. When `False`, `DJANGO_SECRET_KEY` is mandatory and secure-cookie flags turn on |
| `DJANGO_SECRET_KEY` | none (dev key only if `DEBUG=True`) | Django secret key |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated hosts |
| `SITE_URL` | `http://127.0.0.1:8000` | Builds links in emails |
| `EMAIL_BACKEND` | console backend | Use `django.core.mail.backends.smtp.EmailBackend` for real delivery |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` | empty / `587` / `True` | SMTP settings |
| `DEFAULT_FROM_EMAIL` | `TalentFlow Recruitment <recruitment@localhost.invalid>` | Sender address |
| `HR_NOTIFICATION_EMAIL` | empty | If set, HR gets an email per new application and it appears in the homepage contact section |
| `HR_PHONE` | set in `settings.py` | HR contact number shown on the site |
| `GROQ_API_KEY` | empty | Enables optional AI wording help in the composer |
| `GROQ_MODEL` | set in `settings.py` | Model identifier for that integration |
| `HR_DEMO_PASSWORD` | random | Password for the demo user created by `seed_demo` |

Never commit `.env`. Delivery status is `sent` only when the configured backend name contains `smtp`.

---

## 15. Routes & API Reference

### Pages

| Area | Routes |
|---|---|
| Public | `/`, `/get-started/`, `/careers/`, `/jobs/`, `/jobs/<slug>/`, `/apply/`, `/apply/success/<reference>/`, `/track/` |
| HR (staff only) | `/hr/login/`, `/hr/`, `/hr/candidates/`, `/hr/pipeline/`, `/hr/analytics/`, `/hr/search/?q=`, `/hr/jobs/`, `/hr/jobs/new/`, `/hr/jobs/<slug>/`, `/hr/jobs/<slug>/edit/`, `/hr/applications/<id>/`, `/hr/applications/<id>/email/`, `/hr/applications/<id>/move/` (POST), `/hr/applications/<id>/resume/` |

### REST API

Base path `/api/`. JSON responses. Protected endpoints accept a Django session or HTTP Basic (use HTTPS in production) and require an active `is_staff` user.

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| `POST` | `/api/applications/` | Submit an application (JSON or multipart with CV) | Public, throttled 30/hour |
| `GET` | `/api/applications/` | List applications; filters `?q=`, `?position=`, `?status=` | HR |
| `GET` | `/api/applications/<id>/` | Full detail with status history and notifications | HR |
| `PATCH` | `/api/applications/<id>/status/` | Change status (`status`, optional `note`) | HR |
| `POST` | `/api/applications/<id>/acknowledgement/` | Prepare (and optionally send) the acknowledgement | HR |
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
  "application_reference": "TF-2026-0001",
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

> Jobs, analytics, the pipeline board and the email composer are available through the HTML interface; there are no dedicated REST endpoints for them.

---

## 16. Security & Engineering Practices

### Implemented

| Area | Practice |
|---|---|
| Authentication | Django session login for HR; inactive and non-staff users are blocked |
| Authorization | `hr_required` on every HR view (including the pipeline move endpoint); `IsHRUser` on HR API endpoints; non-staff receive 403 |
| Input validation | Shared validators for name, phone, LinkedIn, position (must be an open job), length limits, consent. Job form validates unique title and required skills |
| File upload safety | Extension allow-list (PDF, DOC, DOCX), 2 MB limit, file signature check, CVs downloaded only through a permission-checked view |
| Data integrity | Atomic save of application plus first status entry; partial unique constraint prevents duplicate active applications; transitions enforced server-side, never trusted from the browser |
| Error handling | Email, notification and scoring failures are logged and recorded, never lost applications. Branded 403, 404 and 500 pages |
| Honest delivery state | `sent` only for real SMTP acceptance |
| Privacy | HR notes and scores are not exposed on candidate pages or the tracking endpoint |
| API protection | Scoped throttling on public endpoints, CSRF on HTML forms and on the drag-and-drop endpoint |
| Secrets | Configuration from environment; refuses to start with `DEBUG=False` and no secret key |
| Front-end safety | Toast text is inserted as text, not HTML. Fonts are self-hosted, so pages make no third-party requests |
| Accessibility | Skip link, visible focus states, labelled controls, keyboard-accessible "Move to" alternative to drag and drop, `prefers-reduced-motion` support |

### Recommended before production
- Replace SQLite with PostgreSQL and add backups.
- Serve static and media files through a proper web server or object storage; add HTTPS and HSTS.
- Add rate limiting and lockout on the HR login form.
- Add virus scanning for uploaded CVs.
- Disable Basic auth for the API or move to tokens; add broader audit logging.
- Add role separation (recruiter versus admin) and data-retention or deletion tooling for candidate data.
- Add CI to run the test suite on every commit.

---

## 17. Testing & Verification

```bash
python manage.py test tests -v 2
```

**65 tests, all passing** (33 original plus 32 for the TalentFlow release). Coverage: application submission and validation, duplicates, CV validation, stage rules, notification and email behaviour, HR and API permissions, job pages, scoring, homepage and branding, pipeline moves (valid, illegal, final, non-AJAX), job create, edit, close and validation, analytics and empty-database rendering, global search and access control on every new HR route. The full per-test list is in `docs/test_results.txt`.

**Browser verification (Playwright + Chromium):**
- 43 scripted interactions: 42 passed. The 43rd failed only because debug mode shows Django's own 404 page; the branded 404 is covered by a unit test with debug off.
- Covered: login, sidebar collapse persistence, `/` search shortcut, creating and closing a job with confirmation, a full candidate application, tracking by reference, select-based and drag-and-drop moves, refused backward moves, reject confirmation, notes, timeline, mobile drawer.
- 31 pages loaded at desktop, tablet and mobile widths with zero console errors, failed requests or horizontal overflow.

Other checks: `manage.py check` clean, no pending migrations, all templates compile, `pyflakes` clean.

**Not verified:** real SMTP delivery and the optional AI wording feature (they need credentials).

---

## 18. Known Limitations

- **No public HR registration**, by design. Staff accounts are created by an administrator. Multi-company use would need workspaces and per-company data separation first.
- **Single-tenant:** all staff see all candidates.
- **Jobs and applications are linked by title**, not a foreign key; a job's title is therefore locked after the first applicant.
- **Interview scheduling** (calendar, slots) is not implemented.
- **SQLite and local media storage** are for development and demos.
- The match score is keyword-based and advisory; it does not understand context.
- Pixel headings use Silkscreen, which has capital letters only.

---

## 19. Roadmap

Planned enhancements, **not** existing features.

| Area | Idea |
|---|---|
| Messaging | WhatsApp (Meta Cloud API) and SMS notifications with opt-in consent, stage-based message templates, delivery webhooks and a mock provider for local development |
| Resume intelligence | Resume parsing and automatic skill extraction |
| Matching | Semantic matching beyond keyword rules, with the same explainability |
| Interview management | Slot proposals, calendar invitations and reminders |
| Communication | Automatic status emails (opt-in), templates managed in the UI |
| Analytics | Source tracking, exportable reports |
| Access control | Granular roles and per-job hiring teams |
| Data model | Foreign key between applications and jobs |
| Platform | PostgreSQL, Docker, CI/CD, background task queue |
| Compliance | Retention policies, candidate data export and deletion |

---

## 20. Contributing

1. Fork the repository and create a feature branch.
2. Keep business rules in `services.py`, `scoring.py` or `analytics.py`, not in views.
3. Add or update tests for any behaviour change and run `python manage.py test`.
4. Do not commit `.env`, `db.sqlite3` or the `media/` folder.
5. Open a pull request describing the change and how it was tested.

---

## 21. License

No license file is currently included. Add a `LICENSE` file (for example MIT) before publishing publicly, and update this section.

---

## 22. Author & Contact

**Abdullah Imran**, AI/ML Engineer, Lahore, Pakistan

- Email: abdullahmran96@gmail.com
- LinkedIn: [linkedin.com/in/abdullah-imran-211658230](https://linkedin.com/in/abdullah-imran-211658230)
- GitHub: [github.com/abdullahmran-101](https://github.com/abdullahmran-101)

<div align="center">

**TalentFlow** · Simplify Hiring. Discover Better Talent.

</div>
