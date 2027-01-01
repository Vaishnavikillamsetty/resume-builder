# AI-Driven Resume Builder

The AI-Driven Resume Builder is a web-based application designed to help users create professional, well-structured resumes easily.  
It uses AI-assisted logic to guide users while filling resume details and allows real-time preview and PDF download.

This project focuses on improving resume quality, saving time, and making resume creation accessible to students and freshers.

---

## 🚀 Features

- User registration and login system
- Resume creation with structured sections:
  - Personal details
  - Education
  - Skills
  - Projects
  - Experience
- AI-assisted suggestions for resume content
- Live resume preview
- Download resume as PDF
- Secure data storage using SQLite
- Clean and user-friendly interface

---

## 🛠️ Tech Stack

**Frontend**
- HTML
- CSS
- JavaScript

**Backend**
- Django (Python)

**Database**
- SQLite

**Other Tools**
- Django Templates
- PDF generation library

---

## ⚙️ Installation & Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/ai-driven-resume-builder.git
   ```

2. Navigate to the project directory:
   ```bash
   cd ai-driven-resume-builder
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create your settings file, and install the language model:
   ```bash
   cp .env.example .env
   python -m spacy download en_core_web_sm
   ```

5. Run database migrations:
   ```bash
   python manage.py migrate
   ```

6. Start the development server:
   ```bash
   python manage.py runserver
   ```

7. Open in browser:
   ```
   http://127.0.0.1:8000/
   ```

---

## 🔐 Account Creation & Login

- This application currently supports login functionality only.
- User accounts are created manually using Django’s built-in command:

```bash
python manage.py createsuperuser
```

---

## 🎯 Use Case

- Students and freshers creating resumes
- Internship and job applications
- Learning full-stack web development using Django

---

## 📌 Future Enhancements

- Advanced AI-based resume analysis
- Multiple resume templates
- Skill gap suggestions
- Resume scoring system
- Cloud-based storage

---

## 👩‍💻 Author

**Vaishnavi Killamsetty**  
B.Tech Information Technology  
Aspiring Full Stack Developer

---

## 📄 License

This project is for educational and learning purposes.
