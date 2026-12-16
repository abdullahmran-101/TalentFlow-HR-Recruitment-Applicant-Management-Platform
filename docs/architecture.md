# Architecture

| Layer | Choice |
|---|---|
| Backend | Django 5/6, Django REST Framework |
| Database | SQLite (`CandidateApplication`, `StatusChange`, `Notification`) |
| Frontend | Django templates, one CSS file, two small JS files (progressive enhancement only) |
| Email | Django email backend (console by default, SMTP optional) |
| Optional AI | Optional AI wording help for emails, with template fallback |

```
config/                 settings (env driven), root urls
recruitment/            models, validators, forms, services (workflow), views (HTML), api_views + serializers (REST)
notifications/          email/notification services, optional Groq helper, Notification model, email templates
templates/ static/      HexaClicks-branded UI
tests/                  33 automated tests
```

## Design decisions
- **Services layer.** `recruitment/services.py` is the only place that creates applications or changes status. The HTML form and the REST API both call it, so rules cannot drift apart.
- **Validators on model fields.** The form and the serializer inherit identical validation (phone, name, LinkedIn, position, resume type/size/content).
- **Honest delivery status.** `sent` is recorded only when `REAL_EMAIL_DELIVERY` (an SMTP backend) accepted the message. The console backend yields `draft`.
- **AI is optional and constrained.** Only name, position and reference are sent. Output containing decision language (shortlist, reject, offer, interview...) or missing the reference is discarded in favour of the template. It never changes a status.
- **Access control.** HR pages use `hr_required` (login + `is_staff`); API HR endpoints use `IsHRUser`. Resumes are stored under random names outside any public URL and downloaded only through an HR-only view.
- **Public tracking** exposes only reference, position, status label and two dates; throttled.
