import React from "react";
export default function Result({ data }) {
  return (
    <div className="mt-6 bg-white p-4 rounded shadow">
      <p><b>Match %:</b> {data.result.match_percentage}%</p>
      <p><b>Matched Skills:</b> {data.result.matched_skills.join(", ")}</p>
      <p><b>Missing Skills:</b> {data.result.missing_skills.join(", ")}</p>
    </div>
  );
}
