# ADHD Awareness Chatbot Backend

A production-ready AI chatbot backend for an ADHD awareness application targeted at college professors. Built with FastAPI and the Groq API.

## 🎯 Overview

This chatbot helps college professors:
- Understand ADHD-related student behaviors
- Implement effective classroom strategies
- Support students without making medical diagnoses
- Navigate challenging classroom situations with empathy

### Key Features

- **Intelligent Behavior Detection**: Automatically categorizes questions by behavior type (hyperactivity, inattention, impulsivity)
- **Evidence-Based Guidance**: Provides practical, research-informed strategies
- **Safety First**: Never diagnoses or provides medical advice
- **Production Ready**: Includes error handling, logging, and proper configuration

## 📁 Project Structure

```
adhd-chatbot-backend/
├── app/
│   ├── __init__.py           # Package initialization
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py         # Configuration and settings
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py        # Pydantic request/response models
│   ├── services/
│   │   ├── __init__.py
│   │   └── ai_service.py     # Groq AI integration
│   └── utils/
│       ├── __init__.py
│       └── behavior_detector.py  # Behavior detection logic
├── tests/
│   └── test_api.py           # API tests
├── main.py                   # FastAPI application entry point
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- A Groq API key

### Step 1: Get a Groq API Key

1. Visit [Groq Console](https://console.groq.com/keys)
2. Sign in to your account
3. Click "Create API Key"
4. Copy your API key

### Step 2: Set Up the Environment

```bash
# Navigate to the project directory
cd adhd-chatbot-backend

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy the environment template
cp .env.example .env

# Edit .env and add your Groq API key
# GROQ_API_KEY=your_actual_api_key_here
```

### Step 3: Run the Server

```bash
# Development mode with auto-reload
uvicorn main:app --reload

# Or run directly
python main.py
```

The API will be available at: `http://localhost:8000`

### Step 4: Test the API

**Using the interactive documentation:**
- Open `http://localhost:8000/docs` in your browser
- Try the `/api/v1/ask` endpoint directly

**Using curl:**

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Ask a question
curl -X POST http://localhost:8000/api/v1/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "My student keeps fidgeting during lectures. What can I do?"}'
```

**Using Python requests:**

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/ask",
    json={"question": "A student frequently interrupts during discussions. How should I handle this?"}
)
print(response.json())
```

## 📖 API Documentation

### Endpoints

#### `GET /`
Root endpoint with API information.

#### `GET /api/v1/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00"
}
```

#### `POST /api/v1/ask`
Submit a question and receive guidance.

**Request:**
```json
{
  "question": "My student keeps fidgeting during lectures. What can I do?"
}
```

**Response:**
```json
{
  "answer": "**What might be happening:**\n...\n\n**What you can do:**\n• ...\n\n**Extra tip:**\n...\n\nRemember: This is general guidance and not a medical diagnosis.",
  "behavior_detected": "hyperactivity",
  "timestamp": "2024-01-15T10:30:00"
}
```

## 🔧 Configuration

Configuration is managed through environment variables. Create a `.env` file based on `.env.example`:

| Variable | Description | Default |
|----------|-------------|---------|
| `GROQ_API_KEY` | Your Groq API key (required) | - |
| `GROQ_MODEL` | Groq model to use | `llama-3.3-70b-versatile` |
| `DEBUG` | Enable debug mode | `false` |
| `MAX_QUESTION_LENGTH` | Maximum question length | `2000` |
| `MAX_OUTPUT_TOKENS` | Maximum response length | `1024` |
| `TEMPERATURE` | AI creativity (0-1) | `0.7` |

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies (already in requirements.txt)
pip install pytest pytest-asyncio

# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/
```

## 🏭 Production Deployment

### Using Gunicorn

```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Using Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["gunicorn", "main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

Build and run:
```bash
docker build -t adhd-chatbot .
docker run -p 8000:8000 -e GROQ_API_KEY=your_key adhd-chatbot
```

## 🛡️ Security Considerations

1. **API Key Protection**: Never commit your `.env` file. Add it to `.gitignore`
2. **Rate Limiting**: Consider adding rate limiting for production use
3. **Input Validation**: All inputs are validated with Pydantic
4. **Error Messages**: Production errors don't expose internal details

## 🤝 Behavior Detection

The chatbot automatically detects these behavior categories:

| Behavior | Keywords Detected |
|----------|-------------------|
| **Hyperactivity** | fidgeting, restless, can't sit still, squirming, tapping |
| **Inattention** | distracted, can't focus, daydreaming, forgetful, zoning out |
| **Impulsivity** | interrupting, blurts out, impulsive, can't wait, rushing |

## 📝 Response Format

Every response follows this structure:

1. **What might be happening**: Brief explanation
2. **What you can do**: Actionable strategies (bullet points)
3. **Extra tip**: Additional insight (when relevant)
4. **Disclaimer**: Medical disclaimer

## 🔍 Troubleshooting

### "GROQ_API_KEY not set"
Make sure your `.env` file exists and contains your API key.

### "Failed to generate response"
- Verify your API key is valid
- Check your internet connection
- Ensure the Groq API is accessible

### "Module not found"
Activate your virtual environment and reinstall dependencies:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## 📄 License

MIT License - feel free to use this for educational purposes.

## 🙏 Acknowledgments

- Groq API for AI capabilities
- FastAPI for the excellent web framework
- The ADHD education community for inspiration
