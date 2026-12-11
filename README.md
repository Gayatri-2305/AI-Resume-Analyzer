# AI Resume Analyzer

A full-stack resume analysis project built with **React, Python, FastAPI, NLP, scikit-learn and MongoDB**.

The application accepts a PDF/DOCX resume and a job description. It extracts resume text, detects skills, compares the resume with the job description, calculates an indicative match score, identifies missing skills and provides improvement suggestions.

> Important: The score is an educational estimate based on a transparent skill-coverage and TF-IDF text-similarity formula. It is not a real ATS score, hiring decision, or guarantee of selection.

## Features

- Upload PDF and DOCX resumes (maximum 5 MB).
- Extract text from resumes.
- Detect skills using a configurable skills dictionary.
- Compare detected resume skills with job-description skills.
- Calculate skill coverage and TF-IDF cosine similarity.
- Generate an indicative blended match score.
- Identify matched, missing and additional skills.
- Display improvement suggestions.
- Save analysis history to MongoDB when configured.
- Responsive React dashboard.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React, HTML, CSS, JavaScript, Vite |
| API | Python, FastAPI |
| Resume parsing | pdfplumber, python-docx |
| NLP / similarity | scikit-learn, TF-IDF, cosine similarity |
| Database | MongoDB / MongoDB Atlas (optional) |

## Project structure

```text
ai-resume-analyzer/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── requirements.txt
│   ├── .env.example
│   └── services/
│       ├── __init__.py
│       ├── parser.py
│       └── analyzer.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── .env.example
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       └── styles.css
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10 or newer
- Node.js 18 or newer
- npm
- MongoDB local installation or MongoDB Atlas account (optional)

## Run the backend

Open a terminal in the project folder:

```bash
cd backend
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt**
```cmd
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies and start the API:

```bash
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

The API runs at `http://localhost:8000`. Interactive API documentation is at `http://localhost:8000/docs`.

## Run the frontend

Open a second terminal in the project folder:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal, usually `http://localhost:5173`.

The frontend expects the API at `http://localhost:8000` by default. To change it, copy `frontend/.env.example` to `frontend/.env` and set `VITE_API_URL`.

## Configure MongoDB (optional)

The application can analyze resumes without MongoDB. Without a database connection, reports are returned but not stored.

For MongoDB Atlas:

1. Create a MongoDB Atlas cluster.
2. Create a database user.
3. Configure network access for your development machine.
4. Copy the connection string.
5. Copy `backend/.env.example` to `backend/.env`.
6. Set `MONGODB_URI` to your connection string and optionally change `MONGODB_DATABASE`.

Example:

```env
MONGODB_URI=mongodb+srv://<username>:<password>@<cluster-url>/
MONGODB_DATABASE=resume_analyzer
FRONTEND_ORIGINS=http://localhost:5173
```

Do not commit `.env` files or database credentials to GitHub.

## How the match score is calculated

The backend calculates:

- **Skill coverage:** percentage of job-description skills also detected in the resume.
- **Text similarity:** TF-IDF cosine similarity between the resume text and job description.
- **Blended match score:** 70% skill coverage + 30% text similarity.

This is a simple, explainable baseline. The skills list is maintained in `backend/services/analyzer.py` and can be extended. Skill detection is keyword-based, so it may miss synonyms or context.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/api/health` | Health check |
| POST | `/api/analyze` | Analyze a resume |
| GET | `/api/history` | Get recent saved reports |

## Test the API

Start the backend, then open `http://localhost:8000/docs`. Use `POST /api/analyze` and provide:
- a PDF or DOCX resume
- a job description
- an optional candidate name

## GitHub upload

From the root project folder:

```bash
git init
git add .
git commit -m "Initial AI Resume Analyzer project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your own GitHub repository URL.

## Future enhancements

- Semantic matching using Sentence Transformers.
- Better skill extraction with a curated taxonomy and synonym mapping.
- Role recommendations using a labeled resume dataset.
- Authentication and user profiles.
- More robust ATS formatting checks.
- Exportable PDF reports.
- Unit tests and deployment.

## Responsible use

Use this project as a career-support tool, not as an automated hiring decision-maker. Review extracted information and recommendations manually. Do not upload resumes without permission, and avoid storing unnecessary personal data.
