const API_BASE_URL = "http://localhost:8000";

export async function analyzeJob(jobDescription) {
  try {
    const response = await fetch(`${API_BASE_URL}/analyze-job`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        job_description: jobDescription,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();

      throw new Error(
        errorData.detail || "Failed to analyze job description."
      );
    }

    const data = await response.json();

    return data;
  } catch (error) {
        const message =
            error.message || "Unable to analyze this job description. Please try again.";

        throw new Error(message);
    }
}

export async function getJobAnalyses() {
  try {
    const response = await fetch(`${API_BASE_URL}/job-analyses`);

    if (!response.ok) {
      throw new Error("Failed to fetch job analysis history.");
    }

    return await response.json();

  } catch (error) {
    console.error("History fetching error:", error);
    throw error;
  }
}

export async function getJobAnalysisById(recordId) {
  try {
    const response = await fetch(
      `${API_BASE_URL}/job-analyses/${recordId}`
    );

    if (!response.ok) {
      throw new Error("Failed to retrieve job analysis.");
    }

    return await response.json();

  } catch (error) {
    console.error("Job analysis retrieval error:", error);
    throw error;
  }
}