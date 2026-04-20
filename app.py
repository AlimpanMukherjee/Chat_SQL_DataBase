# import os
# from pathlib import Path

# import streamlit as st
# from langchain_community.agent_toolkits import SQLDatabaseToolkit
# from langchain_community.agent_toolkits.sql.base import create_sql_agent
# from langchain_community.callbacks.streamlit import StreamlitCallbackHandler
# from langchain_community.utilities import SQLDatabase
# from langchain_groq import ChatGroq

# st.set_page_config(page_title="LangChain: Chat with SQL DB", page_icon=":robot_face:")
# st.title("LangChain: Chat with SQL DB")

# LOCALDB = "USE_LOCALDB"
# MYSQL = "USE_MYSQL"

# radio_opt = ["Use SQLite 3 Database student.db", "Connect to your SQL Database"]
# select_opt = st.sidebar.radio(label="Choose the database", options=radio_opt)

# if radio_opt.index(select_opt) == 1:
#     db_uri = MYSQL
#     mysql_host = st.sidebar.text_input("Provide MySQL Host")
#     mysql_user = st.sidebar.text_input("MYSQL User")
#     mysql_password = st.sidebar.text_input("MYSQL password", type="password")
#     mysql_db = st.sidebar.text_input("MYSQL Database")
# else:
#     db_uri = LOCALDB
#     mysql_host = mysql_user = mysql_password = mysql_db = None

# api_key = st.sidebar.text_input(
#     "Enter your Groq API key:",
#     value=os.getenv("GROQ_API_KEY", ""),
#     type="password",
# )

# if not api_key:
#     st.info("Please enter your Groq API key")
#     st.stop()

# llm = ChatGroq(model_name="llama-3.3-70b-versatile", groq_api_key=api_key)


# @st.cache_resource(ttl="2h")
# def configure_db(db_uri, mysql_host=None, mysql_user=None, mysql_password=None, mysql_db=None):
#     if db_uri == LOCALDB:
#         dbfilepath = (Path(__file__).parent / "student.db").resolve()
#         return SQLDatabase.from_uri(f"sqlite:///{dbfilepath}", include_tables=["STUDENT"])

#     if not (mysql_host and mysql_user and mysql_password and mysql_db):
#         st.info("Please enter all MySQL connection details")
#         st.stop()

#     return SQLDatabase.from_uri(
#         f"mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}/{mysql_db}"
#     )


# if db_uri == MYSQL:
#     db = configure_db(db_uri, mysql_host, mysql_user, mysql_password, mysql_db)
# else:
#     db = configure_db(db_uri)

# toolkit = SQLDatabaseToolkit(db=db, llm=llm)

# agent = create_sql_agent(
#     llm=llm,
#     toolkit=toolkit,
#     verbose=True,
#     max_iterations=8,
#     early_stopping_method="force",
# )

# if "messages" not in st.session_state or st.sidebar.button("Clear conversation"):
#     st.session_state["messages"] = [{"role": "assistant", "content": "How can I help you?"}]

# for msg in st.session_state.messages:
#     st.chat_message(msg["role"]).write(msg["content"])

# user_query = st.chat_input("Ask a question about your database")

# if user_query:
#     st.session_state.messages.append({"role": "user", "content": user_query})
#     st.chat_message("user").write(user_query)

#     with st.chat_message("assistant"):
#         streamlit_callback = StreamlitCallbackHandler(st.container())
#         response = agent.invoke(
#             {
#                 "input": (
#                     "Use the database tools to answer the question. "
#                     "After you get the SQL query result, stop and return the final answer. "
#                     "Do not keep checking tables again after getting the result. "
#                     "Do not assume sample data if no rows are returned. "
#                     f"Question: {user_query}"
#                 )
#             },
#             config={"callbacks": [streamlit_callback]},
#         )
#         final_answer = response["output"]
#         st.session_state.messages.append({"role": "assistant", "content": final_answer})
#         st.write(final_answer)


import os
from pathlib import Path
import streamlit as st

from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.agent_toolkits.sql.base import create_sql_agent
from langchain_community.callbacks.streamlit import StreamlitCallbackHandler
from langchain_community.utilities import SQLDatabase
from langchain_groq import ChatGroq

# -------------------- PAGE CONFIG --------------------
st.set_page_config(page_title="Chat with SQLite DB")
st.title("Chat with SQLite Database")

# -------------------- API KEY --------------------
api_key = st.sidebar.text_input(
    "Enter your Groq API key:",
    value=os.getenv("GROQ_API_KEY", ""),
    type="password",
)

if not api_key:
    st.info("Please enter your Groq API key")
    st.stop()

# -------------------- LLM --------------------
llm = ChatGroq(
    model_name="llama-3.3-70b-versatile",
    groq_api_key=api_key,
    streaming=False   # important for stability
)

# -------------------- DATABASE CONFIG --------------------
@st.cache_resource(ttl="2h")
def configure_db():
    dbfilepath = (Path(__file__).parent / "student.db").resolve()

    if not dbfilepath.exists():
        st.error(f"Database not found at: {dbfilepath}")
        st.stop()

    return SQLDatabase.from_uri(
        f"sqlite:///{dbfilepath}",
        include_tables=["STUDENT"]
    )

db = configure_db()

# -------------------- TOOLKIT --------------------
toolkit = SQLDatabaseToolkit(db=db, llm=llm)

# -------------------- AGENT --------------------
agent = create_sql_agent(
    llm=llm,
    toolkit=toolkit,
    verbose=True,
    max_iterations=6,
    early_stopping_method="force",
)

# -------------------- CHAT HISTORY --------------------
if "messages" not in st.session_state or st.sidebar.button("Clear conversation"):
    st.session_state["messages"] = [
        {"role": "assistant", "content": "Ask me anything about the STUDENT table"}
    ]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# -------------------- USER INPUT --------------------
user_query = st.chat_input("Ask a question about your database")

if user_query:
    st.session_state.messages.append({"role": "user", "content": user_query})
    st.chat_message("user").write(user_query)

    with st.chat_message("assistant"):
        streamlit_callback = StreamlitCallbackHandler(st.container())

        response = agent.invoke(
            {
                "input": (
                    "Use SQL to answer the question. "
                    "After getting results, return the final answer immediately. "
                    "Do not loop or check tables repeatedly. "
                    "Do not assume data. Show real results only. "
                    f"Question: {user_query}"
                )
            },
            config={"callbacks": [streamlit_callback]},
        )

        final_answer = response.get("output", str(response))

        st.session_state.messages.append({
            "role": "assistant",
            "content": final_answer
        })

        st.write(final_answer)