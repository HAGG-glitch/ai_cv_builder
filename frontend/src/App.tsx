import { useState } from "react";
import CVForm from "./components/cv/CVFORM";
import JobMatches from "./components/JobMatches";
import type { UserDTO } from "./dtos/user";

// quick demo user — replace with real auth
const demoUser: UserDTO = { id: 1, name: "Demo User", email: "demo@example.com" };

export default function App() {
  const [user] = useState<UserDTO | null>(demoUser);

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto space-y-6">
        <h1 className="text-2xl font-bold">AI-Powered CV Builder</h1>
        <CVForm user={user!} />
        <JobMatches />
      </div>
    </div>
  );
}
