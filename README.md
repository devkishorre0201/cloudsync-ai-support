# CloudSync AI Support
### AI-Powered Customer Support Agent using LangGraph, RAG and Groq

CloudSync AI Support is an AI-powered customer support application designed to handle customer queries, retrieve relevant information from a knowledge base, identify issues requiring human intervention, and manage support tickets.

Built using **LangGraph, LangChain, Groq LLM, FAISS, SQLite and Streamlit**, the project demonstrates how agentic AI workflows can be applied to real-world customer support operations.

## Features

- **AI-Powered Conversations:** Handles customer queries through an interactive chat interface.
- **Retrieval-Augmented Generation (RAG):** Uses FAISS-based vector search to retrieve relevant information from the support knowledge base.
- **Intelligent Escalation Detection:** Identifies queries that require human support.
- **Automated Ticket Management:** Creates support tickets with categories and priority levels.
- **Conversation Management:** Saves, searches, renames and deletes previous conversations.
- **Support Dashboard:** Provides ticket statistics, visualizations, filters and ticket status management.
- **Persistent Storage:** Uses SQLite to store conversations and support tickets.

## Tech Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Agent Workflow | LangGraph |
| LLM Integration | Groq |
| Language Model | OpenAI GPT-OSS 20B via Groq |
| LLM Framework | LangChain |
| Embeddings | HuggingFace Sentence Transformers |
| Vector Database | FAISS |
| Database | SQLite |
| Frontend | Streamlit |
| Data Visualization | Pandas, Altair |

## Architecture

```text
          Customer Query
                |
                v
       Streamlit Chat Interface
                |
                v
          LangGraph Agent
                |
                v
        Knowledge Retrieval
          (FAISS + RAG)
                |
                v
       Escalation Detection
                |
                v
       Response Generation
                |
          +-----+------+
          |            |
          v            v
     AI Response   Support Ticket
                       |
                       v
                  SQLite Database
                       |
                       v
                Admin Dashboard
```

## Project Structure

```text
13-customer-support-agent/
│
├── agent.py
├── app.py
├── chat.py
├── dashboard.py
├── requirements.txt
├── .env.example
├── .gitignore
│
└── .streamlit/
    └── config.toml
```

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/devkishorre0201/500-AI-Agents-Projects.git
```

### 2. Navigate to the Project Directory

```bash
cd 500-AI-Agents-Projects/agents/13-customer-support-agent
```

### 3. Create and Activate a Virtual Environment

```bash
python3 -m venv myenv
source myenv/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file:

```bash
cp .env.example .env
```

Add your Groq API key to the `.env` file:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get your API key from [Groq Console](https://console.groq.com/).

**Important:** Never upload your actual `.env` file or API key to GitHub.

## Running the Application

### Launch the AI Chat Interface

```bash
python -m streamlit run chat.py --server.port 8501
```

Open: http://localhost:8501

### Launch the Support Dashboard

Open a second terminal, activate the same virtual environment, navigate to the project directory, and run:

```bash
python -m streamlit run dashboard.py --server.port 8502
```

Open: http://localhost:8502

Both applications use the same SQLite database, allowing support tickets created through the chat interface to appear in the dashboard.

## Future Improvements

- Integration with external customer support platforms.
- More advanced intent classification and routing.
- Email notifications for escalated tickets.
- Authentication and role-based access control.
- Cloud deployment and production monitoring.

## Author

**Dev Kishore**

B.Tech Computer Science Engineering | AI & Machine Learning

[GitHub Profile](https://github.com/devkishorre0201)

---

*Built as a hands-on project exploring Agentic AI, Retrieval-Augmented Generation and intelligent customer support automation.*