"""Compares a job advert with a resume.

Known skills are found by name, with their common other spellings. spaCy then adds other
nouns that the advert repeats. Without spaCy the first part still works.
"""
import re
from collections import Counter
from functools import lru_cache

# Skill, then other ways to write it.
SKILLS = """
Python; Java; JavaScript, JS; TypeScript, TS; C++, CPP; C#, C sharp; Go, Golang; Rust; Kotlin; Swift; PHP; Ruby; Scala; R programming, R language; MATLAB; Bash, shell scripting; HTML, HTML5; CSS, CSS3; SQL;
React, React.js, ReactJS; Angular; Vue, Vue.js; Next.js, NextJS; Node.js, NodeJS, Node; Express, Express.js; Django; Flask; FastAPI; Spring Boot, Spring; .NET, dotnet, ASP.NET; Laravel; Ruby on Rails, Rails; Tailwind CSS, Tailwind; Bootstrap; jQuery; Redux; GraphQL;
REST APIs, REST API, RESTful APIs, RESTful API, RESTful, REST; Microservices, microservice; WebSockets, WebSocket; Unit testing, unit tests; Test automation, automated testing; Selenium; Cypress; Playwright; Jest; Pytest; JUnit; Postman;
PostgreSQL, Postgres; MySQL; SQLite; Oracle; SQL Server, MSSQL; MongoDB, Mongo; Redis; Cassandra; Elasticsearch; DynamoDB; Firebase; Snowflake; BigQuery;
AWS, Amazon Web Services; Azure; Google Cloud, GCP; Docker; Kubernetes, K8s; Terraform; Ansible; Jenkins; GitHub Actions; CI/CD, CICD, continuous integration, continuous delivery; Linux, Unix; Git; GitHub; GitLab; Nginx; Kafka; RabbitMQ; Airflow; Spark, PySpark; Hadoop; Databricks; dbt;
Machine learning, ML; Deep learning; Artificial intelligence, AI; NLP, natural language processing; Computer vision; Generative AI, GenAI; LLMs, LLM, large language models; RAG, retrieval augmented generation; Prompt engineering; TensorFlow; PyTorch; Keras; scikit-learn, sklearn; Pandas; NumPy; OpenCV; spaCy; Hugging Face; LangChain; MLOps; Statistics; Data analysis, data analytics; Data science; Data engineering; Data visualization, data visualisation; ETL; Power BI; Tableau; Excel, Microsoft Excel; Looker;
Data structures; Algorithms; Object-oriented programming, OOP; System design; Design patterns; Operating systems; Computer networks, networking; Cybersecurity, cyber security, information security; Agile; Scrum; Jira; Figma; UI design, UX design, UI/UX; Accessibility, WCAG; Android; iOS; React Native; Flutter; Embedded systems; IoT, internet of things; Arduino; Raspberry Pi; Blockchain; Salesforce; SAP; SEO;
Communication, communication skills; Teamwork, collaboration, team player; Leadership; Problem solving, problem-solving; Time management; Project management; Stakeholder management; Presentation skills, presentations; Critical thinking; Mentoring; Customer service; Negotiation; Content writing, copywriting; Technical writing, documentation; Digital marketing; Accounting; Budgeting; Recruitment; Sales
"""
# Common English words that are also skill names. They count only when written with a capital letter.
CASED = {'go', 'express', 'spring', 'rust', 'swift', 'node', 'rest', 'spark', 'oracle', 'rails', 'excel', 'ruby', 'scala', 'looker', 'flask', 'react', 'sap', 'ai', 'ml', 'ts', 'js', 'rag', 'jest', 'cypress', 'kafka', 'airflow'}
# Words that adverts repeat but that are not skills.
DULL = set('''ability advantage applicant application apply area background benefit bonus business candidate career client colleague
company contract customer day degree department detail developer development duty employee employer engineer environment equivalent
example experience field good great growth hour industry information insurance internship interview job knowledge level location
manager month need office opportunity opening organisation organization package part people person plus position practice preferred
process product profile project qualification quality range relevant requirement responsibility role salary service skill software
solution staff strong support system task team technology time tool type understanding user vacancy way week work working year years'''.split())


def _pattern(name):
    return re.compile(r'(?<![\w+#.])' + re.escape(name) + r'(?![\w+#])(?!\.\w)', 0 if name.lower() in CASED else re.IGNORECASE)


@lru_cache(maxsize=1)
def _catalogue():
    groups = [[name.strip() for name in entry.split(',')] for entry in SKILLS.replace('\n', ' ').split(';') if entry.strip()]
    return [(names[0], [_pattern(name) for name in names], {name.lower() for name in names}) for names in groups]


@lru_cache(maxsize=1)
def _spacy():
    try:
        import spacy
        return spacy.load('en_core_web_sm', disable=['ner', 'parser'])
    except (ImportError, OSError):
        return None


def find_skills(text):
    """Returns known skills in the text, in the order they first appear."""
    found = []
    for name, patterns, _ in _catalogue():
        places = [match.start() for pattern in patterns if (match := pattern.search(text))]
        if places:
            found.append((min(places), name))
    return [name for _, name in sorted(found)]


def other_words(text, known, limit=8):
    nlp = _spacy()
    if nlp is None:
        return []
    used = {word for name in known for word in re.findall(r'[a-z]+', name.lower())}
    words = Counter(token.lemma_.lower() for token in nlp(text[:20000])
                    if token.pos_ in ('NOUN', 'PROPN') and token.is_alpha and len(token) > 3 and not token.is_stop)
    return [word for word, count in words.most_common() if count > 1 and word not in DULL and word not in used][:limit]


def compare_with_job(job_text, own_skills, resume_text=''):
    """Splits the skills in an advert into listed, mentioned elsewhere in the resume, and missing."""
    own = {skill.strip().lower() for skill in own_skills if skill.strip()}
    wanted = find_skills(job_text)
    aliases = {name: names for name, _, names in _catalogue()}
    listed_text = '\n'.join(own_skills)
    listed = set(find_skills(listed_text)) | {name for name in wanted if aliases[name] & own}
    written = set(find_skills(resume_text))
    # Skills the person typed that are not in the catalogue still count.
    extra = [skill.strip() for skill in own_skills
             if skill.strip() and not find_skills(skill) and _pattern(skill.strip()).search(job_text)]
    have = [name for name in wanted if name in listed] + extra
    mentioned = [name for name in wanted if name not in listed and name in written]
    missing = [name for name in wanted if name not in listed and name not in written]
    total = len(have) + len(mentioned) + len(missing)
    return {'have': have, 'mentioned': mentioned, 'missing': missing, 'total': total,
            'percent': round(100 * len(have) / total) if total else 0,
            'others': other_words(job_text, wanted + extra)}
