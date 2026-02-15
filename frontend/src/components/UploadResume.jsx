import React  from "react";
import { useState } from "react";
import axios from "axios";

export default function UploadResume() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const analyze = async () => {
    if (!file) return alert("Upload resume");

    const formData = new FormData();
    formData.append("resume", file);

    setLoading(true);
    const res = await axios.post("http://127.0.0.1:8000/analyze", formData);
    setResult(res.data);
    setLoading(false);
  };

  const downloadPdf = async () => {
    const res = await axios.post(
      "http://127.0.0.1:8000/export-pdf",
      result,
      { responseType: "blob" }
    );

    const url = window.URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", "AI_Resume_Report.pdf");
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  return (
    <div className="min-h-screen bg-gray-100 flex justify-center pt-10">
      <div className="bg-white shadow-xl rounded-xl p-8 w-[720px]">

        <h1 className="text-2xl font-bold text-center mb-6">
          AI Resume Analyzer
        </h1>

        <input type="file" accept=".pdf" onChange={e => setFile(e.target.files[0])} />

        <button
          onClick={analyze}
          className="bg-blue-600 text-white w-full py-2 rounded mt-4"
        >
          {loading ? "Analyzing..." : "Analyze Resume"}
        </button>

        {result && (
          <div className="space-y-4 mt-6">

            <div className="border p-4 rounded bg-gray-50">
              <h2 className="font-bold">Recruiter Dashboard</h2>
              <p>Best Role: {result.best_role}</p>
              <p>Level: {result.best_level}</p>
              <p>Match Score: {result.match_score}%</p>
              <p className="text-blue-700">{result.recruiter_decision}</p>
            </div>

            <div className="border p-4 rounded">
              <h3 className="font-bold">AI Explanation</h3>
              <p>{result.ai_explanation}</p>
            </div>

            <div className="border p-4 rounded">
              <h3 className="font-bold">Top 3 Role Recommendations</h3>
              {result.top_3_roles.map((r, i) => (
                <p key={i}>
                  {r.role} ({r.level}) → {r.score}%
                </p>
              ))}
            </div>

            <div className="border p-4 rounded">
              <h3 className="font-bold">Dashboard Analytics</h3>
              <p>Skill Coverage: {result.analytics.skill_coverage_percent}%</p>
              <p>Matched Skills: {result.analytics.matched_skills_count}</p>
              <p>Missing Skills: {result.analytics.missing_skills_count}</p>
              <p>Readiness: {result.analytics.role_readiness}</p>
            </div>

            <div className="border p-4 rounded">
              <h3 className="font-bold">Learning Roadmap</h3>
              {result.learning_roadmap.map((s, i) => (
                <p key={i}>
                  Learn {s.skill} → +{s.score_gain}%
                </p>
              ))}
            </div>

            <button
              onClick={downloadPdf}
              className="bg-green-600 text-white w-full py-2 rounded"
            >
              Download PDF Report
            </button>

          </div>
        )}
      </div>
    </div>
  );
}





