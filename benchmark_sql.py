import sqlite3
import os
from langchain.tools import tool
import sqlite3
from sqlalchemy import ForeignKey
from sqlalchemy import String, Integer, Boolean, Date
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship
from sqlalchemy import create_engine, MetaData, Table, Column
from sqlalchemy import inspect
from langchain_community.utilities.sql_database import SQLDatabase
import yaml
from langchain.agents import create_agent
from langchain_mistralai.chat_models import ChatMistralAI
import json
import time
from langchain.messages import ToolMessage 
from pprint import pprint
import comparesql
import pandas as pd
import helper
import shutil

#data_base="company" # sakila or company
data_base="sakila"

base_dir_queries="./data/db/sakila/questions/"
base_dir="./data/db/sakila/dataset/sqlite/"
sqlite_db=base_dir+"sakila_master.db"
sqlite_db_create=base_dir+"sakila.sql"

if data_base == "company":
    base_dir_queries="./data/db/company/questions/"
    base_dir="./data/db/company/dataset/sqlite/"
    sqlite_db=base_dir+"employee.db"
    sqlite_db_create=base_dir+"employee.sql"    

def init_sqlite3_db():
    try:
        if not os.path.exists(sqlite_db):
            connection = sqlite3.connect(sqlite_db)
            with open(sqlite_db_create, "r") as infile:
              content = infile.read() # Reads entire remaining content as a string
            #print(content)
            connection.executescript(content)
            connection.commit()
            connection.close()
        
    except Exception as e:
        print(f"Error running SQL query: {e}")

def query_sqlite3_db(query: str) -> list[any]:
    conn = sqlite3.connect(sqlite_db)
    c = conn.cursor()
    c.execute(query)
    matches = c.fetchall()
    c.close()
    return matches
    
init_sqlite3_db();


@tool
def query_sql(query: str) -> list[any]:
    """Run a SQL query on the provided data."""
    try:
        return  query_sqlite3_db(query)
    except Exception as e:  
        serr=f"Error running SQL query: {e}"
        return [serr]  


engine = create_engine("sqlite:///"+sqlite_db, echo=False)
inspector = inspect(engine)
table_names=inspector.get_table_names()
db = SQLDatabase(engine)
sql_schema=db.get_table_info_no_throw([t.strip() for t in table_names])


template = f"""
Create a SQL query to get the required information from the data.

Here is the schema for the SQL database you will work with:
{sql_schema}

Given an input question, create a syntactically correct SQLite query to run, then look at the results of the query and return the answer.
You can order the results by a relevant column to return the most interesting examples in the database.
Never query for all the columns from a specific table, only ask for the relevant columns given the question.
You have access to tools for interacting with the database.
Only use the below tools. Only use the information returned by the below tools to construct your final answer.
You MUST double check your query before executing it. If you get an error while executing a query, rewrite the query and try again.
Only use tools if you are sure a query will get a correct answer. 

tools:
query_sql: returns the entities using a given SQL query.

DO NOT make any DML statements (INSERT, UPDATE, DELETE, DROP etc.) to the database.
Always use double quotes for column names.

Always use the available tools to fetch data.
Only use the results from tools defined above to answer the question.
DO NOT use sample data shown in the table definitions!
DO NOT restrict the number of results with LIMIT clause!
ALWAYS query the data with one tool call only!
"""

temp_dir="./temp/data"
if (not os.path.exists(temp_dir)):
    os.makedirs(temp_dir, exist_ok=True)
model_name="mistral-large-2512llllll"
database_type="sql"
arg_category="base"
experiment_name=model_name+"_medium"
experiment_dir=temp_dir+"/sql_"+experiment_name

llmm = ChatMistralAI(
    model=model_name,
    temperature=0,
    max_retries=2
)

agent = create_agent(
    model=llmm,
    tools=[query_sql],
    system_prompt=template,
)


test_data=[]
for name in os.listdir(base_dir_queries):
    full_path = os.path.join(base_dir_queries, name)
    if os.path.isfile(full_path) and name.endswith('.yaml'):
        testConfig=None
        with open(full_path, 'r') as file:
            testConfig = yaml.safe_load(file)
        test_data.append(testConfig)

if (os.path.exists(experiment_dir)):
    shutil.rmtree(experiment_dir)
    
if (not os.path.exists(experiment_dir)):
    os.makedirs(experiment_dir, exist_ok=True)

questions=[]
answerOK=[]
category=[]
tags ={
"tag1":[],
"tag2":[],
"tag3":[],
"tag4":[],
"tag5":[],
}
test_id=[]
lastAnswerModel=None
lastAnswerRef=None

log_file=temp_dir+"/log_sql_"+data_base+"_"+experiment_name+".txt"

# Writing text to a file (overwrites if exists)
with open(log_file, "w", encoding="utf-8") as f:
   f.write("Log\n")

def add_log(line):
   with open(log_file, "a", encoding="utf-8") as f:
      f.write(str(line)+"\n")


def checkAgentCall(output):
    if len(output['messages'])>=4 and type(output['messages'][-2]) is ToolMessage:
        return{
            "firstTry":len(output['messages'])==4,
            "isOk": type(output['messages'][-2]) is ToolMessage,
            "answer": output['messages'][-2].content,
            "query" : output['messages'][-3].tool_calls[0]['args']['query']
        }
    else:
        return {
         "firstTry": True,
         "isOk": False,
         "answer": "",
         "query" : ""
       }
    
def get_answer(question):
    output=agent.invoke(
    {"messages": [{"role": "user", "content": question}]}
    )
    ana=checkAgentCall(output)
    
    value=output["messages"][-1]
    if value != None and hasattr(value, 'content') and value.content is not None:
        if type(value.content) == str:
            ana['modelAnswer']=value.content.strip()
            return ana
        else:
            ana['modelAnswer']=f"Error:{str(value.content)}"
            return ana
    else:
        ana['modelAnswer']=f"No data!"
        return ana

#res=get_answer("Please give me the count of all films.")
#print(res)
#exit(0)

def check_answer_sql(questions, answerOK, add_log, qa,answerm):
    try:
        q=qa["question"]
        sql=qa["sql_ref"]
        ref=[]
        if sql != None and len(sql)>0:
            ref=query_sqlite3_db(sql)
        sref=json.dumps(ref)
        atype=qa["category"]
        add_log(f"Question: {q}")
        answer=answerm
        add_log(answer)
        add_log('###############')
        add_log(sref)
        iOKAnswer=0
        jref=json.loads(sref)
        janswer=[[]]
        janswer=answer['answer']
        copo=False
        if 'notoolcall' in category:
            copo=janswer==None or len(janswer)==0  
        else:
            copo=comparesql.compare(janswer,jref)
        if copo:
            iOKAnswer=1
        answerOK.append(iOKAnswer)
        questions.append(q)
        add_log("Result: "+str(copo))
        if iOKAnswer==0:
            if "query" in answer:
                add_log("Query:\n"+answer["query"])
        add_log("----")
    except Exception as e:
        add_log(f"Error: {str(e)}")
        answerOK.append(0)
        questions.append(qa["question"])



def add_error(cat,question, itry):
   if itry==2:
      category.append(cat)
      questions.append(question)
      answerOK.append(0)

   


pprint(test_data[0])
def main():

            # Create and run the agent
           
            #[1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1]
            total_tests=len(test_data)
            for i in range(0,100):
                print(i)
                query = test_data[i]["question"]
                tagsa=test_data[i]["category"];
                helper.add_tags(tags, tagsa)
                ntest=i+1
                sntest=data_base+"_"+f"{ntest:03d}"
                test_id.append(sntest)
                add_log("Test: "+sntest)
                #print(query)
                for itry in range(0,3):
                    try:
                        agent_response=helper.load_test_result_if_exists(experiment_dir, sntest)
                        if agent_response is None:
                            agent_response = agent.invoke({"messages": query})
                            helper.save_test_result(experiment_dir, sntest, agent_response)

                        co=agent_response['messages']
                        pprint(co)
                        #continue
                        klo=helper.checkAgentCall(agent_response)
                        #pprint(klo)
                        check_answer_sql(questions, answerOK, add_log, test_data[i],klo)
                        print(answerOK)
                        category.append(arg_category)
                        time.sleep(1)
                        break
                    except Exception as err:
                        add_error(arg_category, test_data[i]["question"],itry)
                        print(answerOK)
                        time.sleep(1)
                        add_log("Error: "+ str(err))
            df = pd.DataFrame({
                "questions":questions,
                "okAnswer": answerOK,
                 "tag1": tags["tag1"],
                 "tag2": tags["tag2"],
                 "tag3": tags["tag3"],
                 "tag4": tags["tag4"],
                 "tag5": tags["tag5"]
                },index=test_id)
            df.to_pickle("./temp/data/result_sql_"+ data_base + "_" + experiment_name+ ".pkl")          

main()