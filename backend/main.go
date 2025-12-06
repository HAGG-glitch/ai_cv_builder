package main

import (
    "log"
    "os"

    "github.com/gin-contrib/cors"
    "github.com/gin-gonic/gin"
    "time"

    "github.com/yourname/ai-cv-backend/handlers"
)

func main() {
    // Read config from env, give defaults
    port := os.Getenv("PORT")
    if port == "" {
        port = "8080"
    }

    r := gin.Default()

    // CORS - allow local frontend - change origin for production
    r.Use(cors.New(cors.Config{
        AllowOrigins:     []string{"http://localhost:5173", "http://localhost:3000", "*"},
        AllowMethods:     []string{"GET", "POST", "PUT", "DELETE", "OPTIONS"},
        AllowHeaders:     []string{"Origin", "Content-Type", "Authorization"},
        ExposeHeaders:    []string{"Content-Length"},
        AllowCredentials: true,
        MaxAge:           12 * time.Hour,
    }))

    api := r.Group("/api")
    {
        api.POST("/cv/generate", handlers.GenerateCVHandler)
        api.POST("/cv/pdf", handlers.GeneratePDFHandler)
        api.GET("/cv/list", handlers.ListCVsHandler)
        api.POST("/jobs/match", handlers.MatchJobsHandler)

        // Admin job endpoints
        api.POST("/admin/upload_job", handlers.AdminUploadJobHandler)
        api.GET("/admin/list_jobs", handlers.AdminListJobsHandler)
        api.POST("/admin/upload_jobs_file", handlers.AdminUploadJobsFileHandler)
    }

    log.Printf("Starting Go backend on :%s\n", port)
    if err := r.Run(":" + port); err != nil {
        log.Fatalf("server error: %v", err)
    }
}
