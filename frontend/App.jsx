import { useEffect, useState } from "react";
import { FileText, Upload, BrainCircuit, Target, CheckCircle2, AlertCircle, History, Sparkles } from "lucide-react";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function SkillList({ title, skills, kind }) {
  return (
    <section className="result-section">
      <h3>{title} <span className="count">{skills?.length || 0}</span></h3>
      {skills?.length ? (
        <div className="chips">{skills.map(skill => <span className={`chip ${kind}`} key={skill}>{skill}</span>)}</div>
      ) : <p className="muted">No skills detected in this category.</p>}
    </section>
  );
}

export default function App() {
  const [file, setFile] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [candidateName, setCandidateName] = useState("");
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadHistory() {
    try {
      const response = await fetch(`${API_URL}/api/history`);
      const data = await response.json();
      setHistory(data.items || []);
    } catch {
      setHistory([]);
    }
  }

  useEffect(() => { loadHistory(); }, []);

  function handleFileChange(event) {
    const selected = event.target.files?.[0];
    setResult(null);
    setError("");
    if (!selected) return;
    const allowed = [".pdf", ".docx"];
    if (!allowed.some(ext => selected.name.toLowerCase().endsWith(ext))) {
      setFile(null);
      setError("Please choose a PDF or DOCX file.");
      return;
    }
    if (selected.size > 5 * 1024 * 1024) {
      setFile(null);
      setError("File size must be 5 MB or less.");
      return;
    }
    setFile(selected);
  }

  async function handleAnalyze(event) {
    event.preventDefault();
    setError("");
    setResult(null);
    if (!file) return setError("Please upload your resume first.");
    if (jobDescription.trim().length < 30) return setError("Please enter a more detailed job description (at least 30 characters).");

    const formData = new FormData();
    formData.append("resume", file);
    formData.append("job_description", jobDescription);
    formData.append("candidate_name", candidateName);

    setLoading(true);
    try {
      const response = await fetch(`${API_URL}/api/analyze`, { method: "POST", body: formData });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Analysis failed. Please try again.");
      setResult(data);
      loadHistory();
    } catch (err) {
      setError(err.message || "Could not connect to the backend. Check that the Python API is running.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <header className="topbar">
        <a className="brand" href="#"><span className="brand-icon"><BrainCircuit size={22}/></span> Resume<span>IQ</span></a>
        <span className="top-note">AI-powered career assistant</span>
      </header>

      <section className="hero">
        <div className="eyebrow"><Sparkles size={15}/> SMART RESUME ANALYSIS</div>
        <h1>Make your resume<br/><span>job-ready.</span></h1>
        <p>Compare your resume with a job description, discover skill gaps and get practical improvement suggestions.</p>
      </section>

      <div className="content-grid">
        <form className="panel form-panel" onSubmit={handleAnalyze}>
          <div className="panel-heading">
            <div><span className="step">01</span><h2>Upload & analyze</h2></div>
            <p>Provide your resume and target job details.</p>
          </div>

          <label className="field-label" htmlFor="candidate">Your name <span>(optional)</span></label>
          <input id="candidate" value={candidateName} onChange={e => setCandidateName(e.target.value)} placeholder="Enter your name"/>

          <label className="field-label">Resume file</label>
          <label className={`upload-box ${file ? "has-file" : ""}`}>
            <input type="file" accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document" onChange={handleFileChange}/>
            <span className="upload-icon"><Upload size={22}/></span>
            <strong>{file ? file.name : "Choose your resume"}</strong>
            <span>{file ? `${(file.size / 1024).toFixed(0)} KB · Ready to analyze` : "PDF or DOCX · Maximum 5 MB"}</span>
          </label>

          <label className="field-label" htmlFor="job">Job description</label>
          <textarea id="job" rows="8" value={jobDescription} onChange={e => setJobDescription(e.target.value)} placeholder="Paste the job description here. Include responsibilities, required skills and qualifications..."/>

          {error && <div className="error"><AlertCircle size={17}/>{error}</div>}
          <button className="primary-btn" disabled={loading}>
            {loading ? "Analyzing resume..." : <><Target size={18}/> Analyze my resume</>}
          </button>
          <p className="privacy-note"><FileText size={14}/> Uploads are processed for analysis. Avoid uploading sensitive personal information.</p>
        </form>

        <section className="panel result-panel">
          <div className="panel-heading">
            <div><span className="step">02</span><h2>Analysis report</h2></div>
            <p>Your job-fit insights will appear here.</p>
          </div>

          {!result && !loading && (
            <div className="empty-state">
              <div className="empty-art"><BrainCircuit size={42}/></div>
              <h3>Ready when you are</h3>
              <p>Upload a resume and add a job description to generate your personalized analysis.</p>
              <div className="empty-points"><span><CheckCircle2 size={15}/> Skill matching</span><span><CheckCircle2 size={15}/> Gap detection</span><span><CheckCircle2 size={15}/> Improvement tips</span></div>
            </div>
          )}
          {loading && <div className="loading-state"><div className="spinner"/><h3>Analyzing your resume</h3><p>Extracting text and comparing skills...</p></div>}

          {result && (
            <div className="report">
              <div className="score-row">
                <div className="score-circle" style={{"--score": `${result.match_score}%`}}><div><strong>{result.match_score}%</strong><small>Match score</small></div></div>
                <div><h3>{result.match_score >= 75 ? "Strong alignment" : result.match_score >= 45 ? "Some alignment" : "Room to improve"}</h3><p>Estimated match for {result.candidate_name}.</p></div>
              </div>
              <div className="metric-grid">
                <div className="metric"><span>Skill coverage</span><strong>{result.skill_coverage}%</strong></div>
                <div className="metric"><span>Text similarity</span><strong>{result.text_similarity}%</strong></div>
              </div>
              <SkillList title="Matched skills" skills={result.matched_skills} kind="matched"/>
              <SkillList title="Skills to develop" skills={result.missing_skills} kind="missing"/>
              <SkillList title="Other resume skills" skills={result.additional_skills} kind="other"/>
              <section className="result-section">
                <h3><Sparkles size={17}/> Improvement suggestions</h3>
                <ul className="suggestions">{result.suggestions.map((tip, i) => <li key={i}>{tip}</li>)}</ul>
              </section>
              <p className="disclaimer">{result.disclaimer}</p>
              <button className="secondary-btn" onClick={() => window.print()}>Print / Save report</button>
              <p className="saved-note">{result.saved_to_database ? "Analysis saved to MongoDB." : "MongoDB is not connected; this analysis was not saved."}</p>
            </div>
          )}
        </section>
      </div>

      <section className="panel history-panel">
        <div className="history-title"><div><History size={19}/><h2>Recent analyses</h2></div><button className="text-btn" onClick={loadHistory}>Refresh</button></div>
        {history.length === 0 ? <p className="muted">No saved analyses yet. Connect MongoDB to keep a history of reports.</p> : (
          <div className="history-list">{history.map((item, i) => <div className="history-item" key={`${item.created_at}-${i}`}><div><strong>{item.candidate_name || "Candidate"}</strong><small>{item.filename} · {new Date(item.created_at).toLocaleString()}</small></div><b>{item.match_score}%</b></div>)}</div>
        )}
      </section>
      <footer>ResumeIQ · Built with React, Python, NLP and MongoDB</footer>
    </main>
  );
}
