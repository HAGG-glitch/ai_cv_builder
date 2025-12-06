import { api } from "../api";

interface JobMatch {
  // Add properties based on your application's expected job match shape
  id: string;
  title: string;
  // ... add other fields as necessary
}

export async function matchJobs(skills: string[]): Promise<JobMatch[]> {
  const res = await api.post<{ matches: JobMatch[] }>("/api/jobs/match", { skills });
  return res.data.matches ?? [];
}
