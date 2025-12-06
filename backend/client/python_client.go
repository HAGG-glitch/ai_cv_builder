package client

import (
    "bytes"
    "context"
    "encoding/json"
    "errors"
    "io"
    "net/http"
    "os"
    "time"
)

var (
    // PYTHON_BASE_URL env var, default to local 5000
    PythonBaseURL = func() string {
        if u := os.Getenv("PYTHON_BASE_URL"); u != "" {
            return u
        }
        return "http://localhost:5000"
    }()
    httpClient = &http.Client{
        Timeout: 8 * time.Second,
    }
)

// helper: POST JSON with retries
func PostJSONWithRetry(ctx context.Context, path string, payload interface{}, out interface{}) error {
    bodyBytes, err := json.Marshal(payload)
    if err != nil {
        return err
    }

    url := PythonBaseURL + path
    // simple retry loop with backoff
    var lastErr error
    attempts := 3
    backoff := 300 * time.Millisecond
    for i := 0; i < attempts; i++ {
        req, err := http.NewRequestWithContext(ctx, "POST", url, bytes.NewBuffer(bodyBytes))
        if err != nil {
            return err
        }
        req.Header.Set("Content-Type", "application/json")

        resp, err := httpClient.Do(req)
        if err != nil {
            lastErr = err
            time.Sleep(backoff)
            backoff *= 2
            continue
        }

        // read response
        data, err := io.ReadAll(resp.Body)
        resp.Body.Close()
        if err != nil {
            lastErr = err
            time.Sleep(backoff)
            backoff *= 2
            continue
        }

        if resp.StatusCode >= 200 && resp.StatusCode < 300 {
            if out != nil {
                if err := json.Unmarshal(data, out); err != nil {
                    return err
                }
            }
            return nil
        } else {
            // return server error message if available
            lastErr = errors.New(string(data))
            // if server returned 5xx, retry
            if resp.StatusCode >= 500 {
                time.Sleep(backoff)
                backoff *= 2
                continue
            } else {
                return lastErr
            }
        }
    }
    return lastErr
}

// helper: POST form/file to python admin upload endpoint
func PostFile(ctx context.Context, path string, body io.Reader, contentType string, out interface{}) error {
    url := PythonBaseURL + path
    req, err := http.NewRequestWithContext(ctx, "POST", url, body)
    if err != nil {
        return err
    }
    req.Header.Set("Content-Type", contentType)
    resp, err := httpClient.Do(req)
    if err != nil {
        return err
    }
    defer resp.Body.Close()
    data, err := io.ReadAll(resp.Body)
    if err != nil {
        return err
    }
    if resp.StatusCode >= 200 && resp.StatusCode < 300 {
        if out != nil {
            if err := json.Unmarshal(data, out); err != nil {
                return err
            }
        }
        return nil
    }
    return errors.New(string(data))
}
