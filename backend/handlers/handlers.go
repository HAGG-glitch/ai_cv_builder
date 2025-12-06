package handlers

import (
    "context"
    "encoding/json"
    "io"
    "log"
    "net/http"
    "strconv"
    "time"

    "github.com/gin-gonic/gin"
    "github.com/yourname/ai-cv-backend/client"
    "github.com/yourname/ai-cv-backend/models"
)

// in-memory store
var (
    cvs      = []models.CVRecord{}
    nextID   = 1
    timeout  = 8 * time.Second
)

// GenerateCVHandler proxies input to Python AI microservice and returns stored CV
func GenerateCVHandler(c *gin.Context) {
    var payload models.CVCreateRequest
    if err := c.BindJSON(&payload); err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
        return
    }

    // call python -> POST /cv/generate_cv
    ctx, cancel := context.WithTimeout(context.Background(), timeout)
    defer cancel()

    var aiResp map[string]interface{}
    if err := client.PostJSONWithRetry(ctx, "/cv/generate_cv", payload, &aiResp); err != nil {
        log.Printf("python generate_cv error: %v", err)
        c.JSON(http.StatusInternalServerError, gin.H{"error": "ai service unreachable", "detail": err.Error()})
        return
    }

    // merge payload + aiResp and save minimal record
    record := models.CVRecord{
        ID:         nextID,
        UserID:     payload.UserID,
        FullName:   payload.FullName,
        Email:      payload.Email,
        Skills:     payload.Skills,
        Experience: payload.Experience,
        Education:  payload.Education,
    }
    // attach returned summary/pdf if present
    if summary, ok := aiResp["summary"]; ok {
        record.Summary = summary
    }
    if pdf, ok := aiResp["pdf_url"]; ok {
        if s, ok := pdf.(string); ok {
            record.PDFUrl = s
        }
    }

    nextID++
    cvs = append(cvs, record)
    c.JSON(http.StatusCreated, record)
}

// GeneratePDFHandler proxies to python /cv/generate_pdf or uses provided pdf generator
func GeneratePDFHandler(c *gin.Context) {
    var req struct {
        UserID   int    `json:"user_id"`
        FullName string `json:"full_name"`
        Content  string `json:"content"`
    }
    if err := c.BindJSON(&req); err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
        return
    }

    ctx, cancel := context.WithTimeout(context.Background(), timeout)
    defer cancel()

    var out map[string]interface{}
    if err := client.PostJSONWithRetry(ctx, "/cv/generate_pdf", req, &out); err != nil {
        log.Printf("python generate_pdf error: %v", err)
        c.JSON(http.StatusInternalServerError, gin.H{"error": "pdf service unreachable", "detail": err.Error()})
        return
    }
    c.JSON(http.StatusOK, out)
}

// ListCVsHandler returns saved CVs
func ListCVsHandler(c *gin.Context) {
    c.JSON(http.StatusOK, gin.H{"cvs": cvs})
}

// MatchJobsHandler proxies to python /cv/match_jobs
func MatchJobsHandler(c *gin.Context) {
    var req models.SkillsRequest
    if err := c.BindJSON(&req); err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
        return
    }

    ctx, cancel := context.WithTimeout(context.Background(), timeout)
    defer cancel()

    body := map[string]interface{}{"skills": req.Skills}
    var out map[string]interface{}
    if err := client.PostJSONWithRetry(ctx, "/cv/match_jobs", body, &out); err != nil {
        log.Printf("python match_jobs error: %v", err)
        c.JSON(http.StatusInternalServerError, gin.H{"error": "ai service unreachable", "detail": err.Error()})
        return
    }

    c.JSON(http.StatusOK, out)
}

// AdminUploadJobHandler proxies job creation to python /admin/upload_job
func AdminUploadJobHandler(c *gin.Context) {
    var job models.JobIn
    if err := c.BindJSON(&job); err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
        return
    }
    ctx, cancel := context.WithTimeout(context.Background(), timeout)
    defer cancel()
    var out map[string]interface{}
    if err := client.PostJSONWithRetry(ctx, "/admin/upload_job", job, &out); err != nil {
        log.Printf("python admin upload_job error: %v", err)
        c.JSON(http.StatusInternalServerError, gin.H{"error": "admin service unreachable", "detail": err.Error()})
        return
    }
    c.JSON(http.StatusOK, out)
}

// AdminListJobsHandler proxies to python /admin/list_jobs
func AdminListJobsHandler(c *gin.Context) {
    // GET to python endpoint
    url := client.PythonBaseURL + "/admin/list_jobs"
    ctx, cancel := context.WithTimeout(context.Background(), timeout)
    defer cancel()
    req, _ := http.NewRequestWithContext(ctx, "GET", url, nil)
    resp, err := http.DefaultClient.Do(req)
    if err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": "admin service unreachable", "detail": err.Error()})
        return
    }
    defer resp.Body.Close()
    data, _ := io.ReadAll(resp.Body)
    if resp.StatusCode < 200 || resp.StatusCode >= 300 {
        c.JSON(resp.StatusCode, gin.H{"error": string(data)})
        return
    }
    var out map[string]interface{}
    if err := json.Unmarshal(data, &out); err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": "invalid response from admin service", "detail": err.Error()})
        return
    }
    c.JSON(http.StatusOK, out)
}

// AdminUploadJobsFileHandler proxies uploaded JSON file to python /admin/upload_jobs_file
func AdminUploadJobsFileHandler(c *gin.Context) {
    file, err := c.FormFile("file")
    if err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": "file required"})
        return
    }
    f, err := file.Open()
    if err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
        return
    }
    defer f.Close()

    // stream the file content to python
    data, err := io.ReadAll(f)
    if err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
        return
    }

    // call python client PostJSONWithRetry to /admin/upload_jobs_file expecting JSON body
    ctx, cancel := context.WithTimeout(context.Background(), timeout)
    defer cancel()
    // The python endpoint expects a multipart file; but earlier Python route accepted file upload.
    // We'll call python's /admin/upload_jobs_file directly with the JSON contents.
    var out map[string]interface{}
    if err := client.PostJSONWithRetry(ctx, "/admin/upload_jobs_file", json.RawMessage(data), &out); err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": "admin service unreachable", "detail": err.Error()})
        return
    }

    c.JSON(http.StatusOK, out)
}
