# Resume Press

Write a resume, watch the page take shape as you type, check it against a job advert, and print it.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?style=flat&logo=django&logoColor=white)
![spaCy](https://img.shields.io/badge/spaCy-09A3D5?style=flat&logo=spacy&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat&logo=javascript&logoColor=black)

**Live demo:** not hosted yet. Follow the steps below to run it.

## How it works

```mermaid
flowchart LR
    A["Create an<br/>account"] --> W["Write, with a<br/>live page beside you"]
    W --> P["Print or<br/>save as PDF"]
    W --> C["Compare skills"]
    J["Paste a<br/>job advert"] --> C
    C --> R["Listed, only mentioned,<br/>and missing"]
```

The job check looks for about 150 named skills and their other spellings, so "REST API" and "RESTful APIs" count as one skill. [spaCy](https://spacy.io) then adds other words the advert repeats. Everything runs on your own server, and no text goes to an AI company.

## Features

- Accounts, with each person's resume and photo visible only to them
- Experience, education, skills and certificates that you can add, edit and remove
- A page that updates while you type, and one clean layout for printing
- A job check that separates skills you list, skills you only mention, and skills you lack
- All sections are saved together, or nothing is saved if a field is wrong

## Security

- Ten wrong passwords lock that username for 15 minutes
- Photos must be real JPG, PNG or WebP files under 2 MB
- Everything typed is shown as text, never as HTML
- Secure cookies and HTTPS are on whenever debug is off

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
python manage.py runserver
```

Open http://127.0.0.1:8000 and create an account.

Run the 18 tests with `python manage.py test`.

## Settings

| Variable | When you need it |
| --- | --- |
| `DJANGO_DEBUG` | `true` on your own computer only |
| `DJANGO_SECRET_KEY` | Required when debug is off |
| `DJANGO_ALLOWED_HOSTS` | Your domain, when the site is deployed |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Your site's full address, when deployed |
| `DATABASE_URL` | PostgreSQL address. SQLite is used when it is empty |

## Host it on Render

`render.yaml` describes the service. In Render, choose **New > Blueprint**, pick this repository, and paste a PostgreSQL address for `DATABASE_URL`. The free plan has no permanent disk, so uploaded photos disappear when the service restarts. The text of each resume is in the database and stays.

## Current limits

- There is one resume layout.
- There is no password reset, because accounts do not ask for an email.

## Author

Built by [Vaishnavi Killamsetty](https://github.com/Vaishnavikillamsetty).
