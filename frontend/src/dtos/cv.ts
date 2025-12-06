// DTO returned by backend for a single CV
export interface CVDTO {
  id: number;
  user_id: number;
  full_name: string;
  email: string;
  skills: string;
  experience: string;
  education: string;
  summary?: string;
  pdf_url?: string;
}

// Payload used to create/generate a CV (no id)
export interface CreateCVDTO {
  user_id: number;
  full_name: string;
  email: string;
  skills: string;
  experience: string;
  education: string;
}
