import { api } from "../api";
import type { CreateCVDTO, CVDTO } from "../dtos/cv";

export async function generateCV(payload: CreateCVDTO): Promise<CVDTO> {
  // POST /api/cv/generate -> backend will call python service and persist the CV
  const res = await api.post<CVDTO>("/api/cv/generate", payload);
  return res.data;
}

export async function generatePDF(cvId: number): Promise<{ pdf_url: string }> {
  const res = await api.post<{ pdf_url: string }>(`/api/cv/pdf`, { cv_id: cvId });
  return res.data;
}

export async function fetchCVs(): Promise<CVDTO[]> {
  const res = await api.get<{ cvs: CVDTO[] }>("/api/cv/list");
  const cvs = res.data?.cvs ?? [];
  return Array.isArray(cvs) ? cvs : [];
}
