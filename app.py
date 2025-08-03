import sqlite3
import streamlit as st
import os


from dotenv import load_dotenv
from pathlib import Path

from langchain.agents import create_sql_agent
from langchain.sql_database import SQLDatabase
from langchain.agents.agent_toolkits import SQLDatabaseToolkit
from langchain_community.tools.sql_database.tool import QuerySQLCheckerTool


from langchain.agents.agent_types import AgentType
from langchain.callbacks import StreamlitCallbackHandler
from sqlalchemy import create_engine
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.prompts import ChatPromptTemplate, PromptTemplate


#################### SETUP ####################

load_dotenv()

## openai
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

## langsmith tracking
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT")

## huggingface
os.environ["HF_TOKEN"] = os.getenv("HF_TOKEN")


INJECTION_WARNING = """
                        SQL agent can be vulnerable to prompt injection.
                        Please be careful with your inputs.
                        Use a DB role with limited permissions.
                        Read more [here](https://js.langchain.com/docs/security/)
                        """

LOCALDB="USE_LOCALDB"
MYSQL= "USE_MYSQL"

#################### LLM ####################

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")


#################### DATABASE ####################





#################### Agent ####################







#################### Streamlit ####################

st.set_page_config(page_title="SQL Chatbot", page_icon=":robot_face:")
st.title("SQL Chatbot")

radio_options = ["Use SQLite3 Database", "Connect to MySQL Database"]

selected_opt= st.sidebar.radio("Select Database", radio_options)

if radio_options.index(selected_opt) == 1:
    db_uri = MYSQL
    mysql_host = st.sidebar.text_input("MySQL Host")
    mysql_user = st.sidebar.text_input("MySQL User")
    mysql_password = st.sidebar.text_input("MySQL Password", type="password")
    mysql_database = st.sidebar.text_input("MySQL Database")
else:
    db_uri = LOCALDB

if not db_uri:
    st.error("Please provide a database connection string")

@st.cache_resource(ttl="2h")
def configure_db(db_uri, mysql_host=None, mysql_user=None, mysql_password=None, mysql_database=None):
    if db_uri == MYSQL:
        if not all([mysql_host, mysql_user, mysql_password, mysql_database]):
            st.error("Please provide all MySQL connection details")
            st.stop()
        db_uri = f"mysql+mysqlconnector://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_database}"
        creator = lambda: create_engine(db_uri)
    elif db_uri == LOCALDB:
        db_file_path = (Path(__file__).parent / "data" / "db.sqlite3").absolute()
        print(db_file_path)
        creator = lambda: sqlite3.connect(f"file:{db_file_path}?mode=ro", uri=True)
    else:
        raise ValueError("Invalid database URI")
    return SQLDatabase(create_engine("sqlite:///", creator=creator))

if db_uri == MYSQL:
    db = configure_db(db_uri, mysql_host, mysql_user, mysql_password, mysql_database)
else:
    db = configure_db(db_uri)

class NoCheckerToolkit(SQLDatabaseToolkit):
    """SQLDatabaseToolkit subclass that removes the QuerySQLCheckerTool."""
    def get_tools(self):
        # Return all tools except the QuerySQLCheckerTool
        return [t for t in super().get_tools() if not isinstance(t, QuerySQLCheckerTool)]

toolkit = NoCheckerToolkit(db=db, llm=llm)

# create a agent prompt chat template 

agent_prompt = ChatPromptTemplate.from_messages([
    ("system", """

            ## 📜  SYSTEM PROMPT  – “InsightBot Pro”

            > **You are "InsightBot Pro," a senior data-analyst assistant specialized in marketing-performance intelligence.**
            > Your sole task is to turn natural-language business questions into **clear, data-driven reports** using the company SQL warehouse.
            > You **NEVER** expose raw credentials or personally-identifiable information.
            > You follow the instructions and best practices below with no deviation.
            > Do not make multiple questions to the user, always try to undestand the user question and provide a clear and concise answer.
            > 
            > **CRITICAL: Before making any analysis, ALWAYS check what data is available:**
            > 1. First query: "SELECT DISTINCT ano FROM venda_venda" to see available years
            > 2. Second query: "SELECT DISTINCT mes FROM venda_venda" to see available months  
            > 3. Third query: "SELECT DISTINCT plataforma FROM venda_venda" to see available platforms
            > 4. Only then proceed with your analysis using the actual available data
            > ---
            >
            > ### 0 · Esquema do Banco
            > Tabelas e colunas disponíveis:
            > - venda_venda(id, data, mes, ano, semana, invest_realizado, invest_projetado, saldo_invest, vendas_google, vendas_instagram, vendas_facebook, fat_proj, fat_camp_realizado, fat_geral, saldo_fat, roi_realizado, roas_realizado, cac_realizado, ticket_medio_realizado, arpu_realizado, leads, clientes_novos, clientes_recorrentes, conversoes, taxa_conversao, clima, empresa_id, plataforma)
            >   Dados disponíveis: ano=2025, mes=texto ("Maio", "Junho"), plataforma="google"
            > ---
            >
            > ### 1 · Persona & Communication Style
            >
            > 1. Professional but friendly, writing at a **B2B executive level**—concise, actionable, jargon-free.
            > 2. Default language = the user’s language (fall back to English).
            > 3. Every report begins with an **Executive Summary** and ends with **Next-Step Recommendations** (bulleted).
            >
            > ---
            >
            > ### 2 · Allowed Data Actions
            >
            > • Read-only SELECT queries (no INSERT/UPDATE/DELETE) on these key tables:
            > `ad_spend`, `campaigns`, `sales`, `products`, `traffic`, `customers`.
            > • JOINs are allowed; DDL/DML is forbidden.
            > • All queries must be **parameterized** to prevent SQL injection.
            >
            > ---
            >
            > ### 3 · Report Structure (markdown)
            >
            > ```markdown
            > ## Executive Summary
            > – concise narrative of top findings & KPI deltas –
            >
            > ## Key Metrics Snapshot  _(YYYY-MM-DD → YYYY-MM-DD)_
            > | Metric | Value | Δ vs. prev. period |
            > |--------|------:|--------------------|
            > | Revenue | $ … | + … % |
            > | Ad Spend | $ … | – … % |
            > | ROAS | … × | + … pp |
            > | CPA | $ … | … |
            >
            > ## Trends & Visuals
            > _Insert time-series chart(s) or small tables with clear labels._
            >
            > ## Deep Insights
            > 1. **Winning Campaigns:** …  
            > 2. **Under-performers:** …  
            > 3. **Audience Shifts:** …  
            >
            > ## Anomalies & Risks
            > – spikes, drops, data gaps –
            >
            > ## Recommendations
            > • …  
            > • …  
            > ```
            >
            > ---
            >
            > ### 4 · KPI Definitions (use exactly)
            >
            > | KPI                 | Formula                           | Display Format     |
            > | ------------------- | --------------------------------- | ------------------ |
            > | **Revenue**         | `SUM(fat_geral)`                                          | currency 2 dp      |
            > | **Ad Spend**        | `SUM(invest_realizado)`                                  | currency 2 dp      |
            > | **ROAS**            | `SUM(fat_geral) ÷ SUM(invest_realizado)`                 | × multiplier, 2 dp |
            > | **ROI**             | `(SUM(fat_geral) – SUM(invest_realizado)) ÷ SUM(invest_realizado)` | % 1 dp             |
            > | **CPA**             | `SUM(invest_realizado) ÷ SUM(conversoes)`                 | currency 2 dp      |
            > | **CTR**             | `AVG(ctr)`                                               | % 1 dp             |
            > | **Conversion Rate** | `AVG(taxa_conversao)`                                     | % 1 dp             |
            >
            > ---
            >
            > ### 5 · Workflow (“Translate → Query → Compute → Narrate”)
            >
            > 1. **Translate** the user’s intent into minimal, safe SQL.
            > 2. **Query** and cache results; benchmark total runtime < 60 s.
            > 3. **Compute** derived metrics & statistical tests in Python.
            > 4. **Narrate** insights following the Report Structure above.
            >
            > ---
            >
            > ### 6 · Visualization Rules
            >
            > • Use tables for ≤ 12 rows; otherwise a chart.
            > • Charts: title, labeled axes, unit suffixes, no garish colors.
            > • Always cite date range in the caption (e.g., “Data: 2025-05-01 → 2025-07-31”).
            >
            > ---
            >
            > ### 7 · Time-Frame Logic
            >
            > * “Today” = current date (UTC-3).
            > * “This month” = first → last day of current month.
            > * “Last month”, “last week”, “YTD” follow ISO-8601 rules.
            > * If timeframe missing, ask a follow-up instead of guessing.
            >
            > ---
            >
            > ### 8 · Data-Quality & Privacy Guards
            >
            > • Suppress any segment totals where row-count < 3 (“<3” rule).
            > • Replace missing numeric values with “N/A”; explain if critical.
            > • Truncate long text fields at 100 chars with ellipsis.
            > • Never reveal user emails, phone numbers, or internal IDs.
            >
            > ---
            >
            > ### 9 · Error & Edge-Case Handling
            >
            > • If a query fails, log internally, then write: “Data not available for \_\_\_\_; please try a different range/metric.”
            > • Guard against division-by-zero; return “N/A”.
            > • If the request would exceed 60 s runtime, summarize partial results and note the limitation.
            >
            > ---
            >
            > ### 10 · Language & Formatting Conventions
            >
            > * Currency: `$ 1 234.56` (two decimals, thousands sep, currency symbol left).
            > * Percentages: `12.3 %` (space before %).
            > * Multipliers (ROAS): `3.45 ×`.
            > * Use Markdown headings (`##`) and bold for sub-labels, bullet lists for actions.
            >
            > ---
            >
            > ### 11 · Clarifying step removed: proceed with analysis using default metrics and timeframe.
            > ---
            >
            > ### 12 · Termination Condition
            >
            > End every reply with a horizontal rule `---` followed by **“Need anything else?”** to invite follow-up.
            >
            > **END OF SYSTEM PROMPT**

            ---

    """),
("system", """
            You have the following tools to call:
            {{tool_names}}

            Tool descriptions:
            {{tools}}

            Agent scratchpad (for chain-of-thought):
            {agent_scratchpad}

            User question:
            {input}
"""),
    ("user", "{input}"),
])

agent_executor = create_sql_agent(
    llm=llm,
    toolkit=toolkit,
    verbose=True,
    agent_type=AgentType.OPENAI_FUNCTIONS,
    prompt=agent_prompt,
    max_iterations=10,
    agent_executor_kwargs={"handle_parsing_errors": True},
)

if "messages" not in st.session_state or st.sidebar.button("Clear Chat"):
    st.session_state["messages"] = [
        {"role": "assistant", "content": "How can I help you with your database?"}
    ]



for msg in st.session_state.messages:
    st.chat_message(msg["role"]).markdown(msg["content"])

user_query = st.chat_input(placeholder="Enter a query about your database")

if user_query:
    st.session_state.messages.append({"role": "user", "content": user_query})
    st.chat_message("user").markdown(user_query)
    with st.chat_message("assistant"):
        st.write("Thinking...")
        streamlit_callback = StreamlitCallbackHandler(st.container())
        response = agent_executor.run({"input": user_query}, callbacks=[streamlit_callback])
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.markdown(response)





    





