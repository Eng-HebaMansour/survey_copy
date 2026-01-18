# Survey_generator
A FastAPI-based generative AI system that creates Survey Instrument templates in both English and Arabic using OpenAI language models. 
The API exposes endpoints for creating general surveys using predefined survey types defined within KayanHR systems.
Moreover, it supports survey refinement, with full bilingual (Arabic and English) capabilities.

## Features
Survey Items: Generate survey's items distributed across focus-areas.
Bilingual Support: Automatic English and Arabic generation
Feedback-Based Refinement: Iteratively improve generated content
IP Whitelisting: Secure access control based on IP addresses
Password Authentication: API key-based authentication
Docker Support: Easy deployment with Docker Compose
## Prerequisites
- Python 3.8+
- OpenAI API key
- Internet connection for API access
## Installation
Clone the repository:
```bash 
  git clone https://github.com/kayanhrCO/survey_gen.git
```
cd survey
Install required packages:

``` bash
  pip install -r requirements.txt
```
## Environment Setup
        
1. Create a `.env` file based on the `.env.example`:
```bash
cp .env.example .env
```

2. Configure the following environment variables in your `.env` file:

```bash
APP_ENV="qa"
# API Authentication (Required)
API_AUTH_PASSWORD="your-secure-password-here"

# OpenAI Configuration (Required)
OPENAI_API_KEY="your-openai-api-key"


3. Set up IP whitelisting:
   - Configure your whitelisted IPs in your backend system
   - The API will validate requests against the configured BASE_URL

## Running the API Server

### Local Development

Start the FastAPI server:

```bash
uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

The server will be available at `http://localhost:8000`.

### Using Docker

Run with Docker Compose:

```bash
docker compose up
```

Or build and run manually:

```bash
docker build -t genai-surveygenerator .
docker run -p 8000:8000 --env-file .env gen-ai-api
```

## API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### General Survey

#### Generate General Survey Template
**Endpoint**: `POST /api/survey_ai/v1/general`
**Request Body**:
```json
{
    "thread_id":"Aitrial35",
    "function":"generate",
    "data":{
        "description": "Assess if employees can balance their professional and personal lives.",
        "focus_area" :["Flexibility", "Workload Manageability","Personal Time"],
        "num_questions": 3
        
    },
    "feedback": null
            }

```
**Endpoint**: `GET /api/survey_ai/v1/health_check`

## Authentication

The API uses two layers of authentication:

1. **IP Whitelisting**: Requests are validated against a whitelist of allowed IP addresses
2. **Password Authentication**: All requests (except docs endpoints) require the `X-API-Password` header

Include the password header in all API requests:
```
X-API-Password: your-api-password
```

### Using Docker Compose

The `docker-compose.yml` file:

```bash
docker compose up
```



