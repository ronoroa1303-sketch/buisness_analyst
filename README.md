# Autonomous Business Analyst Agent

An end-to-end intelligent AI system that answers business questions using structured SQL data, unstructured text documents, and time-series forecasting models. Orchaestrated using a robust LangGraph multi-agent pipeline.

## Features
- **Data Agent:** Queries structured SQLite business data via natural language.
- **RAG Agent:** Ingests and queries business documents via FAISS similarity search.
- **Forecasting Agent:** Uses ARIMA and Prophet for time-series forecasting.
- **Insight Agent:** Synthesizes results and generates Plotly charts.
- **Security Agent:** Defends against Prompt Injections and SQL Injections.
- **Testing Agent:** Quality assures answers before they reach the user.

## Project Structure
- `agents/`: LangGraph definitions and Agent modules.
- `app/`: Streamlit Web UI.
- `database/`: SQLite connections and SQLAlchemy models.
- `rag/`: Vector DB and Document loader.
- `forecasting/`: Standard Statsmodels and Prophet forecasting.

## Setup Instructions

### 1. Environment
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configuration
Copy `.env.example` to `.env` and configure your API keys:
```
cp .env.example .env
```
Ensure you have set `GOOGLE_API_KEY`.

### 3. Run Locally
```bash
streamlit run app/streamlit_app.py
```

### 4. Running Tests
```bash
pytest tests/
```

## Docker Deployment

Build the image:
```bash
docker build -t business-analyst-agent .
```

Run the container:
```bash
docker run -p 8501:8501 --env-file .env business-analyst-agent
```

## Security & Best Practices Implemented
1. **Rate Limiting:** IP-based tracking bounds requests per minute.
2. **Pydantic Validation:** Strict enforcement of LLM input and output schemas.
3. **Agentic Firewall:** Pre-flight prompt checks via `security_agent.py`.
4. **SQL Permissions:** Safe dataframe reads; modifying data strictly banned.

## Example Queries
- *Total revenue across product categories.* (Triggers **Data Agent**)
- *Forecast software sales for 12 months.* (Triggers **Data Agent -> Forecast Agent**)
- *Summarize the employee remote work guidelines.* (Triggers **RAG Agent**)
