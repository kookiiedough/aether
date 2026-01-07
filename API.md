# 📡 AETHER API Reference

Complete API documentation for programmatic access to AETHER.

## Base URL

```
http://localhost:8000
```

For production deployments, replace with your actual domain.

## Authentication

AETHER API endpoints do not require authentication (the OpenRouter key is configured server-side via environment variables). 

In production, you should add authentication middleware.

---

## Endpoints

### 1. Health Check

Check if the AETHER server is running and healthy.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "system": "AETHER v1.0 'Stylus'"
}
```

**Example:**
```bash
curl http://localhost:8000/health
```

---

### 2. Generate Report

Initiate expert report generation for a given topic.

**Endpoint:** `POST /api/generate`

**Request Body:**
```json
{
  "topic": "string (3-500 characters)"
}
```

**Response:**
```json
{
  "job_id": "uuid",
  "status": "pending",
  "message": "Report generation started"
}
```

**Status Codes:**
- `200` - Success
- `422` - Validation error (invalid topic)
- `500` - Server error

**Example:**
```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "The Future of Quantum Battery Technology"}'
```

**Response:**
```json
{
  "job_id": "c3a4b2c1-1234-5678-90ab-cdef12345678",
  "status": "pending",
  "message": "Report generation started"
}
```

---

### 3. Check Generation Status

Poll the status of a report generation job.

**Endpoint:** `GET /api/status/{job_id}`

**Path Parameters:**
- `job_id` (string, required) - The UUID returned from `/api/generate`

**Response:**
```json
{
  "job_id": "string",
  "status": "pending | generating_text | parsing | rendering | completed | failed",
  "progress": 0-100,
  "message": "string describing current stage",
  "pdf_url": "string (only when completed)",
  "preview_url": "string | null",
  "error": "string | null"
}
```

**Status Values:**
- `pending` - Job queued
- `generating_text` - LLM is generating the markdown
- `parsing` - Extracting structure and insights
- `rendering` - Creating the PDF
- `completed` - PDF ready for download
- `failed` - Error occurred

**Example:**
```bash
curl http://localhost:8000/api/status/c3a4b2c1-1234-5678-90ab-cdef12345678
```

**Response (In Progress):**
```json
{
  "job_id": "c3a4b2c1-1234-5678-90ab-cdef12345678",
  "status": "generating_text",
  "progress": 45,
  "message": "Expanding report (attempt 1)...",
  "pdf_url": null,
  "preview_url": null,
  "error": null
}
```

**Response (Completed):**
```json
{
  "job_id": "c3a4b2c1-1234-5678-90ab-cdef12345678",
  "status": "completed",
  "progress": 100,
  "message": "Report generated successfully!",
  "pdf_url": "/outputs/Quantum_Battery_Technology_20260107_030000.pdf",
  "preview_url": "/outputs/Quantum_Battery_Technology_20260107_030000.png",
  "error": null
}
```

---

### 4. Download Report

Download the generated PDF report.

**Endpoint:** `GET /api/download/{job_id}`

**Path Parameters:**
- `job_id` (string, required) - The UUID of a completed job

**Response:**
- **Success:** PDF file (Content-Type: application/pdf)
- **Error:** JSON error message

**Status Codes:**
- `200` - Success (PDF file)
- `400` - Report not ready yet
- `404` - Job not found or file not found

**Example:**
```bash
curl http://localhost:8000/api/download/c3a4b2c1-1234-5678-90ab-cdef12345678 \
  -o my_report.pdf
```

---

### 5. Direct PDF Access

Access generated PDFs directly via their URL.

**Endpoint:** `GET /outputs/{filename}`

**Example:**
```bash
curl http://localhost:8000/outputs/Quantum_Battery_Technology_20260107_030000.pdf \
  -o report.pdf
```

**Note:** This endpoint serves static files from the `outputs/` directory.

---

## Complete Workflow Example

### Python

```python
import httpx
import asyncio
import time

async def generate_report(topic: str):
    """Generate a report and download the PDF."""
    base_url = "http://localhost:8000"
    
    async with httpx.AsyncClient(timeout=600.0) as client:
        # Step 1: Start generation
        print(f"Generating report on: {topic}")
        response = await client.post(
            f"{base_url}/api/generate",
            json={"topic": topic}
        )
        data = response.json()
        job_id = data["job_id"]
        print(f"Job ID: {job_id}")
        
        # Step 2: Poll for completion
        while True:
            await asyncio.sleep(2)
            
            status_response = await client.get(
                f"{base_url}/api/status/{job_id}"
            )
            status = status_response.json()
            
            print(f"[{status['progress']}%] {status['message']}")
            
            if status["status"] == "completed":
                # Step 3: Download PDF
                pdf_response = await client.get(
                    f"{base_url}{status['pdf_url']}"
                )
                
                filename = f"{topic.replace(' ', '_')}.pdf"
                with open(filename, "wb") as f:
                    f.write(pdf_response.content)
                
                print(f"✓ Report saved to: {filename}")
                return filename
            
            elif status["status"] == "failed":
                print(f"✗ Generation failed: {status['error']}")
                return None

# Run it
asyncio.run(generate_report("Quantum Computing in Finance"))
```

### JavaScript/Node.js

```javascript
const axios = require('axios');

async function generateReport(topic) {
    const baseUrl = 'http://localhost:8000';
    
    // Step 1: Start generation
    console.log(`Generating report on: ${topic}`);
    const startResponse = await axios.post(`${baseUrl}/api/generate`, {
        topic: topic
    });
    
    const jobId = startResponse.data.job_id;
    console.log(`Job ID: ${jobId}`);
    
    // Step 2: Poll for completion
    while (true) {
        await new Promise(resolve => setTimeout(resolve, 2000));
        
        const statusResponse = await axios.get(
            `${baseUrl}/api/status/${jobId}`
        );
        const status = statusResponse.data;
        
        console.log(`[${status.progress}%] ${status.message}`);
        
        if (status.status === 'completed') {
            // Step 3: Download PDF
            const pdfResponse = await axios.get(
                `${baseUrl}${status.pdf_url}`,
                { responseType: 'arraybuffer' }
            );
            
            const fs = require('fs');
            const filename = `${topic.replace(/\s/g, '_')}.pdf`;
            fs.writeFileSync(filename, pdfResponse.data);
            
            console.log(`✓ Report saved to: ${filename}`);
            return filename;
        } else if (status.status === 'failed') {
            console.log(`✗ Generation failed: ${status.error}`);
            return null;
        }
    }
}

// Run it
generateReport('Quantum Computing in Finance');
```

### cURL Script

```bash
#!/bin/bash

TOPIC="The Future of Quantum Battery Technology"
BASE_URL="http://localhost:8000"

# Start generation
echo "Starting generation for: $TOPIC"
RESPONSE=$(curl -s -X POST "$BASE_URL/api/generate" \
  -H "Content-Type: application/json" \
  -d "{\"topic\": \"$TOPIC\"}")

JOB_ID=$(echo $RESPONSE | jq -r '.job_id')
echo "Job ID: $JOB_ID"

# Poll for completion
while true; do
  sleep 2
  
  STATUS=$(curl -s "$BASE_URL/api/status/$JOB_ID")
  
  STATE=$(echo $STATUS | jq -r '.status')
  PROGRESS=$(echo $STATUS | jq -r '.progress')
  MESSAGE=$(echo $STATUS | jq -r '.message')
  
  echo "[$PROGRESS%] $MESSAGE"
  
  if [ "$STATE" = "completed" ]; then
    PDF_URL=$(echo $STATUS | jq -r '.pdf_url')
    
    echo "Downloading PDF..."
    curl -s "$BASE_URL$PDF_URL" -o "report.pdf"
    
    echo "✓ Report saved to: report.pdf"
    break
  elif [ "$STATE" = "failed" ]; then
    ERROR=$(echo $STATUS | jq -r '.error')
    echo "✗ Generation failed: $ERROR"
    break
  fi
done
```

---

## Error Handling

### Common Error Responses

**422 Validation Error:**
```json
{
  "detail": [
    {
      "loc": ["body", "topic"],
      "msg": "ensure this value has at least 3 characters",
      "type": "value_error.any_str.min_length"
    }
  ]
}
```

**404 Not Found:**
```json
{
  "detail": "Job not found"
}
```

**500 Server Error:**
```json
{
  "detail": "Internal server error"
}
```

### Best Practices

1. **Validate Input** - Ensure topic is 3-500 characters
2. **Handle Timeouts** - Set appropriate timeouts (5+ minutes)
3. **Implement Retry Logic** - Network issues can occur
4. **Poll Responsibly** - 2-3 second intervals are sufficient
5. **Check Status** - Always verify status is "completed" before downloading
6. **Handle Failures** - Check for "failed" status and display errors

---

## Rate Limits

AETHER itself doesn't implement rate limiting, but:

- **OpenRouter** has rate limits (varies by plan)
- **Server Resources** - Long reports are CPU/memory intensive
- **Recommended:** Max 3-5 concurrent generations

For production, implement:
- Request queuing
- Rate limiting middleware
- User authentication
- Usage quotas

---

## WebSocket Support (Future)

Currently, status polling uses HTTP. A future version may support WebSockets for real-time progress updates:

```javascript
// Future API (not yet implemented)
const ws = new WebSocket('ws://localhost:8000/ws/status');
ws.send(JSON.stringify({ job_id: '...' }));
ws.onmessage = (event) => {
  const status = JSON.parse(event.data);
  console.log(status.progress, status.message);
};
```

---

## Advanced Usage

### Batch Generation

```python
async def generate_batch(topics: list[str]):
    """Generate multiple reports in parallel."""
    tasks = [generate_report(topic) for topic in topics]
    results = await asyncio.gather(*tasks)
    return results

# Generate 5 reports concurrently
topics = [
    "Quantum Computing",
    "Fusion Energy",
    "Neural Interfaces",
    "Sustainable Agriculture",
    "Blockchain Healthcare"
]

results = asyncio.run(generate_batch(topics))
```

### Custom Headers

Add custom headers for tracking:

```python
headers = {
    "X-User-ID": "user123",
    "X-Request-ID": "req456"
}

response = await client.post(
    f"{base_url}/api/generate",
    json={"topic": topic},
    headers=headers
)
```

---

## Integration Examples

### Slack Bot

```python
from slack_bolt import App

app = App(token="...")

@app.command("/aether")
def handle_aether_command(ack, command, say):
    ack()
    topic = command['text']
    
    say(f"🚀 Generating expert report on: {topic}")
    
    # Generate report (synchronous wrapper)
    pdf_path = generate_report_sync(topic)
    
    # Upload to Slack
    app.client.files_upload(
        channels=command['channel_id'],
        file=pdf_path,
        title=f"AETHER Report: {topic}"
    )
```

### Discord Bot

```python
import discord

client = discord.Client()

@client.event
async def on_message(message):
    if message.content.startswith('!report'):
        topic = message.content[8:]
        await message.channel.send(f"🧠 Generating: {topic}")
        
        pdf_path = await generate_report(topic)
        
        await message.channel.send(
            file=discord.File(pdf_path)
        )
```

### Web Webhook

```python
@app.post("/webhook/notion")
async def notion_webhook(request: dict):
    """Generate report when Notion page is created."""
    topic = request['properties']['Topic']['title'][0]['text']['content']
    
    # Start generation
    response = await generate_report(topic)
    
    # Update Notion with PDF link
    # ... Notion API call ...
    
    return {"status": "processing"}
```

---

## Development & Testing

### Mock API for Testing

```python
# Create a mock server for frontend testing
from unittest.mock import Mock

@app.post("/api/generate/mock")
async def mock_generate():
    return {
        "job_id": "mock-123",
        "status": "pending",
        "message": "Mock generation started"
    }
```

### API Client Library (Planned)

```python
# Future: Official AETHER client library
from aether_client import AETHERClient

client = AETHERClient("http://localhost:8000")
report = await client.generate("Quantum Computing")
await report.download("output.pdf")
```

---

**API Version:** v1.0  
**Last Updated:** 2026-01-07  
**Stability:** Production Ready
