import { useState } from "react";
import { analyzeJob } from "./services/api";
import AnalysisResults from "./components/AnalysisResults";
import AnalysisHistory from "./components/AnalysisHistory";
import "./App.css";

function App() {
  const [jobDescription, setJobDescription] = useState("");
  const [historyRefreshTrigger, setHistoryRefreshTrigger] = useState(0);

  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Submit job description for analysis
  async function handleAnalyzeJob() {
    if (!jobDescription.trim()) {
      setError("Please enter a job description.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setAnalysis(null);

      // Send job description to the backend
      const result = await analyzeJob(jobDescription);

      // Display the returned analysis
      setAnalysis(result);

      // Automatically refresh saved analysis history
      setHistoryRefreshTrigger((previous) => previous + 1);

    } catch (err) {
      console.error("Job analysis error:", err);

      setError(
        err.message || "Failed to analyze job description."
      );

    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-container">

      {/* SIDEBAR */}

      <aside className="sidebar">
        <h2>CareerAI</h2>

        <nav>
          <a className="active" href="#">Dashboard</a>
          <a href="#">Job Analysis</a>
          <a href="#">CV Analysis</a>
          <a href="#">Analysis History</a>
          <a href="#">Skill Matching</a>
          <a href="#">Saved Jobs</a>
        </nav>

        <div className="sidebar-footer">
          <p>CareerAI Copilot</p>
          <small>Your career companion</small>
        </div>
      </aside>


      {/* MAIN CONTENT */}

      <main className="main-content">

        {/* TOPBAR */}

        <header className="topbar">
          <div>
            <h1>Dashboard</h1>
            <p>Welcome to CareerAI Copilot</p>
          </div>

          <div className="profile">JD</div>
        </header>


        {/* WELCOME SECTION */}

        <section className="welcome-section">
          <h2>Build your career with AI</h2>

          <p>
            Understand job requirements, identify skills,
            and discover opportunities for growth.
          </p>
        </section>


        {/* JOB ANALYSIS INPUT */}

        <section className="analysis-section">
          <h2>Job Description Analyzer</h2>

          <p>
            Paste a job description below to discover
            the skills and qualifications employers need.
          </p>

          <textarea
            placeholder="Paste your job description here..."
            rows="9"
            value={jobDescription}
            onChange={(event) =>
              setJobDescription(event.target.value)
            }
          />

          <button
            type="button"
            onClick={handleAnalyzeJob}
            disabled={loading}
          >
            {loading ? "Analyzing..." : "Analyze Job"}
          </button>

          {error && (
            <div className="error-message" role="alert">
            <p>{error}</p>

            <button
              onClick={handleAnalyzeJob}
              disabled={loading}
            >
            Try Again
        </button>
    </div>
)}
        </section>


        {/* ANALYSIS RESULTS */}

        <section className="results-container">

          {loading && (
           <div className="loading-message">
           <p>Analyzing job description...</p>
           <p>This may take a little while.</p>
          </div>
          )}

          {!loading && !analysis && !error && (
            <div className="results-section">
              <h2>Analysis Results</h2>
              <p>Your analysis will appear here.</p>
            </div>
          )}

          {analysis && (
            <AnalysisResults analysis={analysis} />
          )}

        </section>


        {/* ANALYSIS HISTORY */}

        <AnalysisHistory
          refreshTrigger={historyRefreshTrigger}
        />

      </main>
    </div>
  );
}

export default App;
