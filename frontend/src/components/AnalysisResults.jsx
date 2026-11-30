function AnalysisResults({ analysis }) {
  if (!analysis) {
    return null;
  }

  return (
    <section className="results-section">
      <h2>Job Analysis Results</h2>

      <div className="result-card">
        <h3>Job Title</h3>
        <p>{analysis.job_title || "Not specified"}</p>
      </div>

      <div className="result-card">
        <h3>Technical Skills</h3>
        <ul>
          {(analysis.required_technical_skills || []).map(
            (skill, index) => (
              <li key={index}>{skill}</li>
            )
          )}
        </ul>
      </div>

      <div className="result-card">
        <h3>Soft Skills</h3>
        <ul>
          {(analysis.required_soft_skills || []).map(
            (skill, index) => (
              <li key={index}>{skill}</li>
            )
          )}
        </ul>
      </div>

      <div className="result-card">
        <h3>Education Requirements</h3>
        <p>
          {analysis.education_requirements || "Not specified"}
        </p>
      </div>

      <div className="result-card">
        <h3>Experience Requirements</h3>
        <p>
          {analysis.experience_requirements || "Not specified"}
        </p>
      </div>

      <div className="result-card">
        <h3>Responsibilities</h3>
        <ul>
          {(analysis.responsibilities || []).map(
            (item, index) => (
              <li key={index}>{item}</li>
            )
          )}
        </ul>
      </div>

      <div className="result-card">
        <h3>Preferred Skills</h3>
        <ul>
          {(analysis.preferred_skills || []).map(
            (skill, index) => (
              <li key={index}>{skill}</li>
            )
          )}
        </ul>
      </div>

      <div className="result-card">
        <h3>Important Keywords</h3>
        <ul>
          {(analysis.important_keywords || []).map(
            (keyword, index) => (
              <li key={index}>{keyword}</li>
            )
          )}
        </ul>
      </div>
    </section>
  );
}

export default AnalysisResults;
