import re
from collections import Counter

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Extend this dictionary as needed. These are examples, not a complete skills taxonomy.
SKILLS = [
    "python", "java", "javascript", "typescript", "c", "c++", "c#", "html", "css",
    "react", "react.js", "node.js", "express", "fastapi", "flask", "django",
    "mongodb", "mysql", "postgresql", "sql", "oracle", "firebase",
    "machine learning", "deep learning", "artificial intelligence", "nlp",
    "natural language processing", "computer vision", "tensorflow", "pytorch",
    "scikit-learn", "pandas", "numpy", "matplotlib", "power bi", "tableau",
    "data analysis", "data visualization", "excel", "statistics",
    "aws", "azure", "google cloud", "docker", "kubernetes", "terraform",
    "git", "github", "linux", "rest api", "api development",
    "data structures", "algorithms", "oops", "object oriented programming",
    "communication", "teamwork", "problem solving", "leadership",
    "agile", "scrum", "testing", "selenium", "cybersecurity", "networking"
]


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower())


def extract_skills(text: str) -> list[str]:
    normalized = normalize(text)
    found = []
    for skill in SKILLS:
        # Match whole phrases/words while allowing punctuation such as React.js.
        pattern = r"(?<![a-z0-9])" + re.escape(skill.lower()) + r"(?![a-z0-9])"
        if re.search(pattern, normalized):
            found.append(skill)
    return sorted(set(found))


def similarity_score(resume_text: str, job_description: str) -> float:
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform([resume_text, job_description])
        return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)
    except ValueError:
        return 0.0


def analyze_resume(resume_text: str, job_description: str) -> dict:
    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_description)

    matched = sorted(set(resume_skills) & set(job_skills))
    missing = sorted(set(job_skills) - set(resume_skills))
    extra = sorted(set(resume_skills) - set(job_skills))

    # A transparent blended score: 70% required-skill coverage + 30% text similarity.
    skill_coverage = (len(matched) / len(job_skills) * 100) if job_skills else 0.0
    text_similarity = similarity_score(resume_text, job_description)
    overall = (0.70 * skill_coverage) + (0.30 * text_similarity)

    suggestions = []
    if missing:
        suggestions.append(
            "If you genuinely have experience with these required skills, add clear evidence "
            "in your skills, projects, coursework or experience sections: " + ", ".join(missing) + "."
        )
    if not re.search(r"\b(project|projects)\b", resume_text, re.I):
        suggestions.append("Consider adding a Projects section with your role, technologies and measurable outcomes.")
    if not re.search(r"\b(internship|intern|experience|work experience)\b", resume_text, re.I):
        suggestions.append("If applicable, include internships, work experience, volunteering or practical training.")
    if not suggestions:
        suggestions.append("Your detected skills cover the listed job skills. Improve the evidence by describing relevant project outcomes.")
    suggestions.append("Use simple headings and a readable, consistent layout. Keep all claims accurate.")

    return {
        "match_score": round(overall, 1),
        "skill_coverage": round(skill_coverage, 1),
        "text_similarity": round(text_similarity, 1),
        "matched_skills": matched,
        "missing_skills": missing,
        "additional_skills": extra,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "suggestions": suggestions,
        "disclaimer": (
            "This score is an estimate based on detected keywords and text similarity. "
            "It is not a real ATS score, hiring decision, or guarantee of selection."
        ),
    }
