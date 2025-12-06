package models

type CVCreateRequest struct {
    UserID    int    `json:"user_id"`
    FullName  string `json:"full_name"`
    Email     string `json:"email"`
    Phone     string `json:"phone,omitempty"`
    Location  string `json:"location,omitempty"`
    Skills    string `json:"skills"`
    Experience string `json:"experience"`
    Education string `json:"education"`
}

type CVRecord struct {
    ID        int         `json:"id"`
    UserID    int         `json:"user_id"`
    FullName  string      `json:"full_name"`
    Email     string      `json:"email"`
    Skills    string      `json:"skills"`
    Experience string     `json:"experience"`
    Education string      `json:"education"`
    Summary   interface{} `json:"summary,omitempty"`
    PDFUrl    string      `json:"pdf_url,omitempty"`
}

type SkillsRequest struct {
    Skills []string `json:"skills"`
}

type JobIn struct {
    Title         string   `json:"title"`
    Company       string   `json:"company"`
    Location      string   `json:"location,omitempty"`
    Description   string   `json:"description"`
    RequiredSkills []string `json:"required_skills"`
    Category      string   `json:"category,omitempty"`
}
