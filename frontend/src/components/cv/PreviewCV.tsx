import type { CVDTO } from "../../dtos/cv";

export default function PreviewCV({ cv }: { cv: CVDTO }) {
  return (
    <div className="card">
      <h2 className="text-lg font-bold">{cv.full_name}</h2>
      <p className="text-sm text-gray-600">{cv.email}</p>
      <hr className="my-2"/>
      <p><strong>Summary</strong></p>
      <p>{cv.summary ?? "—"}</p>
      <p><strong>Skills</strong></p>
      <p>{cv.skills}</p>
      <p><strong>Experience</strong></p>
      <p>{cv.experience}</p>
      <p><strong>Education</strong></p>
      <p>{cv.education}</p>
      {cv.pdf_url && <a href={cv.pdf_url} className="text-blue-600 mt-2 inline-block">Download PDF</a>}
    </div>
  );
}
