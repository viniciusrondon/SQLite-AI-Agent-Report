# SQL Chatbot: Intelligent Database Query Interface

## Abstract

This project implements an intelligent conversational interface for database querying using natural language processing. The system leverages LangChain's SQL agent framework combined with OpenAI's GPT-4o-mini model to provide business intelligence insights through natural language interactions. The application supports both SQLite and MySQL databases, offering a comprehensive solution for data-driven decision making in marketing and business analytics contexts.

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [System Components](#system-components)
- [Data Flow](#data-flow)
- [Installation and Setup](#installation-and-setup)
- [Configuration](#configuration)
- [Usage](#usage)
- [Technical Specifications](#technical-specifications)
- [Security Considerations](#security-considerations)
- [Contributing](#contributing)

## Architecture Overview

The system employs a modular architecture that separates concerns across multiple layers:

```mermaid
graph TB
    subgraph "Presentation Layer"
        UI[Streamlit Web Interface]
    end
    
    subgraph "Application Layer"
        Agent[LangChain SQL Agent]
        Toolkit[SQL Database Toolkit]
        LLM[OpenAI GPT-4o-mini]
    end
    
    subgraph "Data Layer"
        SQLite[(SQLite Database)]
        MySQL[(MySQL Database)]
    end
    
    subgraph "External Services"
        OpenAI[OpenAI API]
        LangSmith[LangSmith Tracking]
    end
    
    UI --> Agent
    Agent --> Toolkit
    Toolkit --> LLM
    LLM --> OpenAI
    Agent --> SQLite
    Agent --> MySQL
    Agent --> LangSmith
```

## System Components

### Core Components Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        UserQuery[User Natural Language Query]
        QueryParser[Query Parser]
    end
    
    subgraph "Intelligence Layer"
        PromptTemplate[System Prompt Template]
        AgentExecutor[Agent Executor]
        SQLGenerator[SQL Query Generator]
    end
    
    subgraph "Database Interface"
        DBConnector[Database Connector]
        QueryExecutor[Query Executor]
        ResultProcessor[Result Processor]
    end
    
    subgraph "Output Generation"
        InsightGenerator[Insight Generator]
        ReportFormatter[Report Formatter]
        ResponseRenderer[Response Renderer]
    end
    
    UserQuery --> QueryParser
    QueryParser --> PromptTemplate
    PromptTemplate --> AgentExecutor
    AgentExecutor --> SQLGenerator
    SQLGenerator --> DBConnector
    DBConnector --> QueryExecutor
    QueryExecutor --> ResultProcessor
    ResultProcessor --> InsightGenerator
    InsightGenerator --> ReportFormatter
    ReportFormatter --> ResponseRenderer
```

## Data Flow

### Query Processing Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant S as Streamlit UI
    participant A as Agent
    participant L as LLM
    participant D as Database
    participant R as Response Handler
    
    U->>S: Submit natural language query
    S->>A: Process query through agent
    A->>L: Generate SQL using LLM
    L->>A: Return SQL query
    A->>D: Execute SQL query
    D->>A: Return query results
    A->>R: Format results into insights
    R->>S: Generate formatted response
    S->>U: Display response to user
```

## Installation and Setup

### Prerequisites

- Python 3.8 or higher
- OpenAI API key
- LangSmith API key (optional, for tracking)
- MySQL server (optional, for MySQL database support)

### Step-by-Step Installation

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd sql-chatbot
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**
   Create a `.env` file in the project root:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   LANGCHAIN_API_KEY=your_langsmith_api_key_here
   LANGCHAIN_PROJECT=your_project_name
   HF_TOKEN=your_huggingface_token_here
   ```

5. **Database Setup**
   - For SQLite: Ensure the database file exists at `data/db.sqlite3`
   - For MySQL: Configure connection parameters in the application

## Configuration

### Database Configuration

The application supports two database configurations:

#### SQLite Configuration
```python
# Default configuration for local development
db_uri = "USE_LOCALDB"
db_file_path = "data/db.sqlite3"
```

#### MySQL Configuration
```python
# Production configuration
db_uri = "USE_MYSQL"
mysql_host = "your_mysql_host"
mysql_user = "your_mysql_user"
mysql_password = "your_mysql_password"
mysql_database = "your_database_name"
```

### Model Configuration

```python
# LLM Configuration
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)

# Embeddings Configuration
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)
```

## Usage

### Starting the Application

```bash
streamlit run app.py
```

### Application Interface

1. **Database Selection**: Choose between SQLite or MySQL database
2. **Connection Configuration**: Enter database credentials if using MySQL
3. **Query Interface**: Submit natural language queries in the chat interface
4. **Results Display**: View formatted reports and insights

### Example Queries

- "Show me revenue trends for the last quarter"
- "What is the ROAS for Google campaigns in May 2025?"
- "Compare conversion rates between platforms"
- "Generate a marketing performance report for this month"

## Technical Specifications

### System Requirements

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| Python | 3.8+ | 3.9+ |
| RAM | 4GB | 8GB+ |
| Storage | 1GB | 5GB+ |
| Network | Stable internet connection | High-speed connection |

### Performance Metrics

- **Query Response Time**: < 60 seconds
- **Concurrent Users**: Up to 10 simultaneous sessions
- **Database Compatibility**: SQLite 3.x, MySQL 5.7+
- **API Rate Limits**: OpenAI API limits apply

### Security Features

- SQL injection prevention through parameterized queries
- Read-only database access
- Environment variable-based credential management
- Input sanitization and validation

## Security Considerations

### Data Protection

```mermaid
graph TD
    subgraph "Security Layers"
        Input[Input Validation]
        Query[Query Sanitization]
        Access[Access Control]
        Output[Output Filtering]
    end
    
    subgraph "Protection Measures"
        Param[Parameterized Queries]
        ReadOnly[Read-Only Access]
        EnvVars[Environment Variables]
        Validation[Input Validation]
    end
    
    Input --> Query
    Query --> Access
    Access --> Output
    Param --> Query
    ReadOnly --> Access
    EnvVars --> Access
    Validation --> Input
```

### Best Practices

1. **Database Security**
   - Use dedicated database users with minimal permissions
   - Implement connection pooling for production environments
   - Regular security audits and updates

2. **API Security**
   - Secure API key storage using environment variables
   - Implement rate limiting for API calls
   - Monitor API usage and costs

3. **Application Security**
   - Input validation and sanitization
   - Error handling without exposing sensitive information
   - Regular dependency updates

## Contributing

### Development Setup

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and add tests
4. Commit your changes: `git commit -m 'Add feature'`
5. Push to the branch: `git push origin feature-name`
6. Submit a pull request

### Code Standards

- Follow PEP 8 style guidelines
- Add comprehensive docstrings
- Include unit tests for new features
- Update documentation for API changes

### Testing

```bash
# Run unit tests
python -m pytest tests/

# Run linting
flake8 app.py

# Run type checking
mypy app.py
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- LangChain for the SQL agent framework
- OpenAI for the GPT-4o-mini model
- Streamlit for the web interface framework
- The open-source community for various dependencies

---

**Note**: This application is designed for educational and research purposes. For production use, additional security measures and compliance considerations should be implemented.
