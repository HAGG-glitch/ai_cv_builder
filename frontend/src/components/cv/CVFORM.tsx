import React, { useState } from "react";
import type { CreateCVDTO, CVDTO } from "../../dtos/cv";
import type { UserDTO } from "../../dtos/user";
import { generateCV } from "../../services/cvServices";
import PreviewCV from "./PreviewCV";

interface Props {
  user: UserDTO;
  onCreated?: (cv: CVDTO) => void;
}

export default function CVForm({ user, onCreated }: Props) {
  const [step, setStep] = useState(1);
  const [fullName, setFullName] = useState(user.name);
  const [email, setEmail] = useState(user.email);
  const [skills, setSkills] = useState("");
  const [experience, setExperience] = useState("");
  const [education, setEducation] = useState("");
  const [loading, setLoading] = useState(false);
  const [preview, setPreview] = useState<CVDTO | null>(null);

  const payload: CreateCVDTO = {
    user_id: user.id,
    full_name: fullName,
    email,
    skills,
    experience,
    education
  };

  async function handleGenerate(e?: React.FormEvent) {
    e?.preventDefault();
    setLoading(true);
    try {
      const cv = await generateCV(payload);
      setPreview(cv);
      onCreated?.(cv);
      setStep(3);
    } catch (err) {
      console.error("generateCV error:", err);
      alert("Failed to generate CV. See console.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h2 className="text-xl font-semibold mb-3">Build your CV</h2>
      {step === 1 && (
        <form onSubmit={(e) => { e.preventDefault(); setStep(2); }}>
          <div className="form-row">
            <label className="block text-sm">Full name</label>
            <input className="w-full border p-2 rounded" value={fullName} onChange={(e)=>setFullName(e.target.value)} />
          </div>
          <div className="form-row">
            <label className="block text-sm">Email</label>
            <input className="w-full border p-2 rounded" value={email} onChange={(e)=>setEmail(e.target.value)} />
          </div>
          <div className="form-actions">
            <button type="submit" className="px-4 py-2 bg-blue-600 text-white rounded">Next</button>
          </div>
        </form>
      )}

      {step === 2 && (
        <form onSubmit={handleGenerate}>
          <div className="form-row">
            <label className="block text-sm">Skills (comma separated)</label>
            <input className="w-full border p-2 rounded" value={skills} onChange={(e)=>setSkills(e.target.value)} />
          </div>
          <div className="form-row">
            <label className="block text-sm">Experience</label>
            <input className="w-full border p-2 rounded" value={experience} onChange={(e)=>setExperience(e.target.value)} />
          </div>
          <div className="form-row">
            <label className="block text-sm">Education</label>
            <input className="w-full border p-2 rounded" value={education} onChange={(e)=>setEducation(e.target.value)} />
          </div>

          <div className="form-actions">
            <button type="button" onClick={() => setStep(1)} className="mr-2 px-3 py-2 border rounded">Back</button>
            <button type="submit" disabled={loading} className="px-4 py-2 bg-green-600 text-white rounded">
              {loading ? "Generating..." : "Generate CV"}
            </button>
          </div>
        </form>
      )}

      {step === 3 && preview && (
        <>
          <div className="mb-4">
            <button onClick={() => { setStep(1); setPreview(null); }} className="mr-2 px-3 py-1 border rounded">Create another</button>
          </div>
          <PreviewCV cv={preview} />
        </>
      )}
    </div>
  );
}
