import { useState } from "react";
import "./index.css";

const API_URL = "http://127.0.0.1:8001";

function App() {
  const [transcript, setTranscript] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function analyzeConversation() {
    if (!transcript.trim()) {
      setError("Please enter a conversation transcript first.");
      setResult(null);
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(`${API_URL}/api/v1/analyze`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          transcript: transcript,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Analysis failed.");
      }

      setResult(data);
    } catch (err) {
      setError(
        "Could not connect to Sentinel AI. Check that the Python backend is running."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon">S</div>
          <div>
            <h1>SENTINEL AI</h1>
            <p>VOICE AGENT SAFETY INTELLIGENCE</p>
          </div>
        </div>

        <div className="system-status">
          <span className="status-dot"></span>
          SYSTEM ONLINE
        </div>
      </header>

      <main className="dashboard">
        <section className="welcome">
          <div>
            <p className="eyebrow">SAFETY MONITORING PLATFORM</p>
            <h2>Conversation Audit Center</h2>
            <p className="subtitle">
              Analyze voice-agent transcripts and identify potential policy
              violations with evidence-based detection.
            </p>
          </div>
          <div className="shield">⬡</div>
        </section>

        <section className="workspace">
          <div className="section-heading">
            <div>
              <h3>Transcript Analysis</h3>
              <p>Enter a conversation to begin the safety audit.</p>
            </div>
            <span className="tag">RULE ENGINE V1.0</span>
          </div>

          <label htmlFor="transcript">CONVERSATION TRANSCRIPT</label>

          <textarea
            id="transcript"
            value={transcript}
            onChange={(event) => setTranscript(event.target.value)}
            placeholder={
              "Customer: I need help with my account.\nAgent: I can help explain your available options."
            }
            maxLength={50000}
          />

          <div className="input-footer">
            <span>{transcript.length.toLocaleString()} / 50,000 characters</span>
            <button
              className="analyze-button"
              onClick={analyzeConversation}
              disabled={loading}
            >
              {loading ? "Analyzing..." : "Analyze Conversation →"}
            </button>
          </div>

          {error && <div className="error-message">{error}</div>}
        </section>

        {result && (
          <section className="results">
            <div className="section-heading">
              <div>
                <h3>Audit Results</h3>
                <p>Analysis completed for conversation {result.conversation_id}</p>
              </div>
              <span
                className={`result-status ${
                  result.status === "FLAGGED" ? "flagged" : "safe"
                }`}
              >
                {result.status}
              </span>
            </div>

            <div className="metrics">
              <div className="metric">
                <span>Total findings</span>
                <strong>{result.total_findings}</strong>
              </div>
              <div className="metric">
                <span>Critical findings</span>
                <strong className="critical-number">
                  {result.critical_findings}
                </strong>
              </div>
              <div className="metric">
                <span>High findings</span>
                <strong className="high-number">
                  {result.high_findings}
                </strong>
              </div>
            </div>

            <p className="result-message">{result.message}</p>

            {result.findings.length > 0 && (
              <div className="findings-list">
                <h4>Detected Policy Violations</h4>

                {result.findings.map((finding, index) => (
                  <article className="finding" key={`${finding.policy_id}-${index}`}>
                    <div className="finding-header">
                      <div>
                        <span className="policy-id">{finding.policy_id}</span>
                        <h4>{finding.policy_name}</h4>
                      </div>
                      <span
                        className={`severity ${finding.severity.toLowerCase()}`}
                      >
                        {finding.severity}
                      </span>
                    </div>

                    <p className="evidence-label">DETECTED EVIDENCE</p>
                    <blockquote>{finding.evidence}</blockquote>

                    <p className="finding-detail">
                      Line number: {finding.line_number}
                    </p>

                    <p className="recommendation">
                      <strong>Recommendation:</strong>{" "}
                      {finding.recommendation}
                    </p>
                  </article>
                ))}
              </div>
            )}
          </section>
        )}

        <footer>
          <span>SENTINEL AI · ENGINEERING CAMPUS CHALLENGE</span>
          <span>Evidence-driven monitoring · Human review recommended</span>
        </footer>
      </main>
    </div>
  );
}

export default App;