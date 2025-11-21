# AI-Powered Infrastructure as Code (IaC) Validator

This project is a Python + Flask application that uses LangChain 0.3.25, ChromaDB, and sentence-transformers for RAG-based validation of IaC files. It detects security, cost, and reliability issues, and provides AI-generated remediation suggestions and code diffs. The frontend supports zip file uploads, dashboard, and compliance reporting (JSON + HTML).

## Features
- Parse Terraform/Bicep files from zip uploads
- Policy engine with 10 rules
- RAG pipeline using LangChain (custom LLM endpoint)
- ChromaDB vector database
- Sentence-transformers for embeddings
- AI-generated remediation and code diffs
- Modern HTML dashboard (file upload, results, reporting)
- JSON + HTML report formats
- No external APIs except private LLM endpoint

## Setup
1. Ensure Python 3.8+ is installed
2. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Set environment variables for LLM endpoint in a `.env` file:
   ```env
   LLM_BASE_URL=http://your-llm-endpoint
   LLM_API_KEY=your-api-key
   ```
5. Run the Flask app:
   ```powershell
   python app.py
   ```
6. Open `http://localhost:5000/ui` in your browser

## Project Structure
- `app.py` - Flask main file
- `services/` - Core backend modules
- `templates/` - HTML templates
- `static/` - UI styling
- `test/` - Sample IaC files

## Policy Rules
- No public storage
- Encryption enabled
- Backup/retention policies
- No open firewall
- Tagging requirements
- VM SKU size limits
- HTTPS enforced
- Logging enabled
- No plaintext secrets
- Orphaned resources detection

## License
MIT
