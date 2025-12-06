CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT UNIQUE NOT NULL,
  password TEXT
);

CREATE TABLE cvs (
  id SERIAL PRIMARY KEY,
  user_id INTEGER REFERENCES users(id),
  full_name TEXT,
  email TEXT,
  summary TEXT,
  skills TEXT,
  experience TEXT,
  education TEXT,
  pdf_url TEXT
);

CREATE TABLE jobs (
  id SERIAL PRIMARY KEY,
  title TEXT,
  company TEXT,
  description TEXT
);


INSERT INTO jobs (title, company, description) VALUES
('Frontend Engineer', 'Acme', 'React + TypeScript developer'),
('Data Analyst', 'DataCo', 'SQL and Python skills required'),
('DevOps Engineer', 'CloudCorp', 'CI/CD, Docker, Kubernetes');
