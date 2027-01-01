# AI-Driven Resume Builder

A Django web app for writing a resume, previewing it, and checking it against a job description.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?style=flat&logo=django&logoColor=white)
![spaCy](https://img.shields.io/badge/spaCy-09A3D5?style=flat&logo=spacy&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white)
![HTML](https://img.shields.io/badge/HTML-E34F26?style=flat&logo=html5&logoColor=white)
![CSS](https://img.shields.io/badge/CSS-663399?style=flat&logo=css&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat&logo=javascript&logoColor=black)

**Live demo:** not hosted yet. Follow the steps below to run it.

## How it works

```mermaid
flowchart LR
    L["Sign in"] --> P["Fill in<br/>your profile"]
    P --> R["Resume preview"]
    R --> D["Print or<br/>save as PDF"]
    P --> M["Compare skills"]
    J["Paste a<br/>job description"] --> K["spaCy finds<br/>keywords"]
    K --> M
    M --> O["Matching and<br/>missing skills"]
```

The job check runs on your own computer with spaCy's English language model. It does not call an outside AI service.

## Features

- A saved profile for each user
- Add, edit and delete education, experience, skills and certifications
- Formatted resume preview that prints or saves as a PDF from the browser
- Job description check that lists matching and missing skills

## Run it locally

Tested with Python 3.10.

```bash
git clone https://github.com/Vaishnavikillamsetty/resume-builder.git
cd resume-builder
python -m venv venv
```

Activate the environment with `venv\Scripts\activate` on Windows, or `source venv/bin/activate` on macOS and Linux. Then:

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000 and sign in with the account you just created. There is no sign-up page yet, so accounts are made with `createsuperuser` or at `/admin/`.

## Settings

| Variable | When you need it |
| --- | --- |
| `DJANGO_DEBUG` | `true` on your own computer only |
| `DJANGO_SECRET_KEY` | Required when debug is off |
| `DJANGO_ALLOWED_HOSTS` | Your domain, when the site is deployed |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Your site's full address, when deployed |

## Current limits

- Skills must match a keyword exactly, so "REST API" and "APIs" count as different skills.
- There is one resume template.

## Author

Built by [Vaishnavi Killamsetty](https://github.com/Vaishnavikillamsetty).
