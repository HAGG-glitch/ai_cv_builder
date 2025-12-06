import React, { useState } from "react";
import { matchJobs } from "../services/jobsServices";

export interface JobMatch {
  title: string;
  company: string;
  description: string;
  score: number;
  [key: string]: unknown; // in case there are extra fields
}

export default function JobMatches() {
  const [skills, setSkills] = useState("");
  const [matches, setMatches] = useState<JobMatch[]>([]);
  const [loading, setLoading] = useState(false);

  async function handleMatch(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      const arr = skills.split(",").map(s => s.trim()).filter(Boolean);
      const res = await matchJobs(arr);
      setMatches(res as unknown as JobMatch[]);
    } catch (err) {
      console.error(err);
      alert("Failed to match jobs");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h3 className="text-lg font-semibold">Find job matches</h3>
      <form onSubmit={handleMatch}>
        <div className="form-row">
          <label htmlFor="skills-input" className="block text-sm">
            Skills (comma separated)
          </label>
          <input
            id="skills-input"
            className="w-full border p-2 rounded"
            value={skills}
            onChange={(e) => setSkills(e.target.value)}
            title="Enter skills, separated by commas"
            placeholder="e.g. Python, React, SQL"
            aria-label="Skills (comma separated)"
          />
        </div>
        <div className="form-actions">
          <button
            type="submit"
            className="px-4 py-2 bg-indigo-600 text-white rounded"
            disabled={loading}
          >
            {loading ? "Searching..." : "Match Jobs"}
          </button>
        </div>
      </form>

      <div className="mt-4">
        {matches.length === 0 && <p>No matches (try different skills)</p>}
        {matches.map((m, i) => (
          <div key={i} className="border p-3 rounded mb-2">
            <div className="font-semibold">{m.title}</div>
            <div className="text-sm text-gray-600">{m.company}</div>
            <p>{m.description}</p>
            <div className="text-xs mt-1">score: {m.score}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
