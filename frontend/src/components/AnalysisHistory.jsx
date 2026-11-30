import { useEffect, useState } from "react";
import {
    getJobAnalyses,
    getJobAnalysisById
} from "../services/api";

function AnalysisHistory({refreshTrigger}) {
    const [analyses, setAnalyses] = useState([]);
    const [selectedAnalysis, setSelectedAnalysis] = useState(null);

    const [loadingHistory, setLoadingHistory] = useState(true);
    const [loadingDetails, setLoadingDetails] = useState(false);

    const [error, setError] = useState("");
    const [detailsError, setDetailsError] = useState("");

    // Fetch history when the component loads
    useEffect(() => {
        fetchHistory();
    }, [refreshTrigger]);

    // Fetch all saved job analyses
    const fetchHistory = async () => {
        try {
            setLoadingHistory(true);
            setError("");

            const data = await getJobAnalyses();

            setAnalyses(Array.isArray(data) ? data : []);

        } catch (err) {
            console.error("Error fetching history:", err);
            setError("Failed to load job analysis history.");
        } finally {
            setLoadingHistory(false);
        }
    };

    // Fetch one saved analysis using its ID
    const handleViewDetails = async (recordId) => {
        try {
            setLoadingDetails(true);
            setDetailsError("");
            setSelectedAnalysis(null);

            const data = await getJobAnalysisById(recordId);

            setSelectedAnalysis(data);

        } catch (err) {
            console.error("Error retrieving analysis:", err);
            setDetailsError("Failed to retrieve this job analysis.");
        } finally {
            setLoadingDetails(false);
        }
    };

    // Format saved date and time
    const formatDate = (date) => {
        if (!date) return "Date unavailable";

        const parsedDate = new Date(date);

        if (Number.isNaN(parsedDate.getTime())) {
            return "Date unavailable";
        }

        return parsedDate.toLocaleString("en-KE", {
            dateStyle: "medium",
            timeStyle: "short"
        });
    };

    // Display arrays as lists
    const renderList = (items) => {
        if (!Array.isArray(items) || items.length === 0) {
            return <p>Not specified</p>;
        }

        return (
            <ul>
                {items.map((item, index) => (
                    <li key={index}>
                        {typeof item === "string"
                            ? item
                            : JSON.stringify(item)}
                    </li>
                ))}
            </ul>
        );
    };

    // Display an analysis section
    const renderSection = (title, items) => (
        <section className="analysis-section" key={title}>
            <h3>{title}</h3>
            {renderList(items)}
        </section>
    );

    const analysisData = selectedAnalysis?.analysis;

    return (
        <div className="analysis-history">

            <h2>Job Analysis History</h2>

            <p>
                View and retrieve your previously analysed job descriptions.
            </p>

            {/* SAVED HISTORY */}

            <div className="history-list">

                <h3>Saved Analyses</h3>

                {loadingHistory && (
                    <div className="loading-state">
                        <div className="spinner"></div>
                        <p>Loading your saved analyses...</p>
                    </div>
                )}

                {error && (
                    <p className="error-message">{error}</p>
                )}

                {!loadingHistory && !error && analyses.length === 0 && (
                    <div className="empty-state">
                        <h3>No saved analyses yet</h3>
                        <p>
                            Your previous job analyses will appear here.
                            Start by submitting a job description for analysis.
                        </p>
                    </div>
                )}

                {!loadingHistory && analyses.map((record) => (
                    <div
                        className={`history-item ${
                            selectedAnalysis?.id === record.id
                                ? "selected"
                                : ""
                        }`}
                        key={record.id}
                    >
                        <div className="history-item-info">
                            <h4>{record.job_title}</h4>

                            <p>
                                Saved: {formatDate(record.created_at)}
                            </p>
                        </div>

                        <button
                            type="button"
                            onClick={() => handleViewDetails(record.id)}
                            disabled={loadingDetails}
                        >
                            View Details
                        </button>
                    </div>
                ))}

            </div>

            {/* SELECTED ANALYSIS */}

            <div className="selected-analysis">

                {loadingDetails && (
                    <div className="loading-state">
                        <div className="spinner"></div>
                        <p>Retrieving analysis details...</p>
                    </div>
                )}

                {detailsError && (
                    <p className="error-message">{detailsError}</p>
                )}

                {!loadingDetails && selectedAnalysis && (
                    <div>

                        <h2>Analysis Details</h2>

                        {/* JOB INFORMATION */}

                        <div className="job-information">

                            <h3>{selectedAnalysis.job_title}</h3>

                            <p>
                                <strong>Original Job Description</strong>
                            </p>

                            <p>{selectedAnalysis.job_description}</p>

                            <p>
                                <strong>Created:</strong>{" "}
                                {formatDate(selectedAnalysis.created_at)}
                            </p>

                        </div>

                        {/* COMPLETE AI ANALYSIS */}

                        {analysisData &&
                        typeof analysisData === "object" ? (

                            <div className="complete-analysis">

                                <h2>Complete Job Analysis</h2>

                                {renderSection(
                                    "Required Technical Skills",
                                    analysisData.required_technical_skills
                                )}

                                {renderSection(
                                    "Soft Skills",
                                    analysisData.soft_skills
                                )}

                                {renderSection(
                                    "Education Requirements",
                                    analysisData.education ??
                                    analysisData.education_requirements
                                )}

                                <section className="analysis-section">
                                    <h3>Experience Requirements</h3>
                                    <p>
                                        {analysisData.experience ||
                                            "Not specified"}
                                    </p>
                                </section>

                                {renderSection(
                                    "Responsibilities",
                                    analysisData.responsibilities
                                )}

                                {renderSection(
                                    "Preferred Skills",
                                    analysisData.preferred_skills
                                )}

                                {renderSection(
                                    "Keywords",
                                    analysisData.keywords
                                )}

                            </div>

                        ) : (
                            <p>
                                No complete analysis data is available
                                for this record.
                            </p>
                        )}

                    </div>
                )}

                {!loadingDetails &&
                    !selectedAnalysis &&
                    !detailsError && (
                        <p>
                            Select a saved job analysis to view its details.
                        </p>
                    )}

            </div>

        </div>
    );
}

export default AnalysisHistory;
