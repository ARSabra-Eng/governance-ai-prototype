# Governance AI Agent Platform

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An AI-powered platform for automating project governance, stage-gate compliance, and providing intelligent insights on project documents, risks, schedules, budgets, stakeholders, and KPIs.

## Features

- **📄 Document Analysis**: Automated analysis of project documents (PDF, DOCX, TXT)
- **🚪 Stage-Gate Compliance**: Assess project compliance at each stage gate
- **⚠️ Risk Analysis**: Intelligent risk categorization and exposure calculation
- **👥 Stakeholder Insights**: Power-interest matrix and engagement recommendations
- **📊 KPI Monitoring**: Track and analyze Key Performance Indicators
- **🤖 AI Agents**: Modular agent architecture for extensible governance automation

## Project Structure

```
governance-ai/
├── src/
│   └── governance_ai/
│       ├── agents/           # AI agent implementations
│       │   ├── governance_agents.py
│       │   └── __init__.py
│       ├── config/           # Configuration management
│       │   ├── settings.py
│       │   └── __init__.py
│       ├── models/           # Data models and schemas
│       │   ├── schemas.py
│       │   └── __init__.py
│       ├── services/         # Business logic services
│       │   ├── document_service.py
│       │   └── __init__.py
│       ├── utils/            # Utility functions
│       ├── main.py           # FastAPI application
│       └── __init__.py
├── tests/
│   ├── unit/                # Unit tests
│   ├── integration/         # Integration tests
│   └── __init__.py
├── data/                    # Document storage
├── docs/                    # Documentation
├── scripts/                 # Utility scripts
├── requirements.txt         # Python dependencies
├── .gitignore
├── README.md
└── LICENSE
```

## Quick Start

### Prerequisites

- Python 3.12+
- pip

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd governance-ai
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables (optional):
```bash
cp .env.example .env
# Edit .env with your settings
```

5. Run the application:
```bash
cd src
python -m governance_ai.main
```

The API will be available at `http://localhost:8000`

### API Documentation

Once running, access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Usage Examples

### Create a Project

```bash
curl -X POST "http://localhost:8000/projects" \
  -H "Content-Type: application/json" \
  -d '{
    "id": "proj-001",
    "name": "New Product Launch",
    "description": "Launch new product line",
    "current_stage": "Planning",
    "budget": 500000
  }'
```

### Assess Stage-Gate Compliance

```bash
curl -X POST "http://localhost:8000/compliance/assess?project_id=proj-001" \
  -H "Content-Type: application/json" \
  -d '["Project plan complete", "Risk register created"]'
```

### Analyze Risks

```bash
curl -X POST "http://localhost:8000/risks/analyze"
```

## Running Tests

```bash
pytest tests/ -v --cov=src/governance_ai
```

## Configuration

Configuration is managed through environment variables or a `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | Governance AI Agent Platform | Application name |
| `API_PORT` | 8000 | API server port |
| `OPENAI_API_KEY` | None | OpenAI API key for LLM features |
| `OPENAI_MODEL` | gpt-4-turbo-preview | LLM model to use |
| `LOG_LEVEL` | INFO | Logging level |

## Architecture

The platform uses a modular agent-based architecture:

1. **Agents**: Specialized AI agents for different governance functions
2. **Services**: Business logic for document processing, analysis, etc.
3. **Models**: Pydantic schemas for data validation
4. **API**: RESTful FastAPI endpoints

## Extending the Platform

### Adding a New Agent

```python
from src.governance_ai.agents.governance_agents import BaseAgent

class CustomAgent(BaseAgent):
    async def execute(self, **kwargs) -> AgentResponse:
        # Implement your custom logic
        pass
```

## Roadmap

- [ ] Database integration (SQLAlchemy)
- [ ] Enhanced LLM document analysis
- [ ] Schedule analysis with network graphs
- [ ] Budget variance tracking
- [ ] Real-time notifications
- [ ] Dashboard UI
- [ ] Multi-project portfolio view

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For issues and questions, please open an issue on the GitHub repository. 
