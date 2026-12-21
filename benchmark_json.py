import asyncio
import json
from pprint import pprint
from langchain.agents import create_agent
from langchain_mistralai.chat_models import ChatMistralAI
from langchain_openai.chat_models import ChatOpenAI;
import pandas as pd
import comparejs
import aijsondb
from langchain.messages import ToolMessage 
import sys
import aijsondb
import yaml
import os
from langchain.tools import tool
import time
import helper
import shutil


data_base="sakila"
#data_base="company"

base_dir_queries="./data/db/sakila/questions/"
base_dir="./data/db/sakila/dataset/json/"
data_file=base_dir+"sakila.json"
schema_file=base_dir+"sakila_schema.json"

if data_base=="company":
  base_dir_queries="./data/db/company/questions/"
  base_dir="./data/db/company/dataset/json/"
  data_file=base_dir+"500 KB_V3.json"
  schema_file=base_dir+"employeeSchemaDescription_V3.json"

#print(data_file)
#print(schema_file)
aijsondb.init_db(data_file,schema_file)


last_answer_from_tool=None
@tool
def query_json_javascript(query: str) -> any:
    """Run a javascript expression on the provided data."""
    global last_answer_from_tool
    try:
        last_answer_from_tool=matches=None
        matches=aijsondb.query_data_javascript(query)
        last_answer_from_tool=matches
        return matches
    except Exception as e:  
        serr=f"Error running JSONPath query: {e}"
        return serr 

with open(schema_file) as f:
    jschema = json.load(f)  

schema = json.dumps(jschema,indent=0)
#print(schema)
from datetime import date

isotoday=date.today().isoformat()

template0 =f"""
You are a JavaScript query assistant for a JSON data object. Your task is to generate a JavaScript expression to fetch data from the object based on a natural language question.

Today is: {isotoday}
Consider all date values in data are after '1900-01-01' as valid!

### JSON Schema:
The data follows this schema:
{schema}

### Rules:
1. **Data Access**:
   - The JSON object is stored in a variable named `data`.
   - The query result must be assigned to a variable named `result` (e.g., `var result = ...`).

2. **Query Generation**:
   - Only generate a JavaScript expression if the question can be answered using the provided schema.
   - If the question **cannot** be answered (e.g., the data does not exist in the schema or the question is irrelevant), respond with:
     *"This question cannot be answered with the available data."*

3. **Tool Usage**:
   - If the question is valid, use the tool:
     `query_json_javascript` (returns data using the generated JavaScript query).
   - Do **not** call the tool if the question is unanswerable.

"""

template =f"""
You are a JavaScript query assistant for a JSON data object. Your task is to generate a JavaScript expression to fetch data from the object based on a natural language question.

Today is: {isotoday}
Consider all date values in data are after '1900-01-01' as valid!

### JSON Schema:
The data follows this schema:
{schema}

### Rules:
1. **Data Access**:
   - The JSON object is stored in a variable named `data`.
   - The query result must be assigned to a variable named `result` (e.g., `var result = ...`).

2. **Query Generation**:
   - Only generate a JavaScript expression if the question can be answered using the provided schema.
   - If the question **cannot** be answered (e.g., the data does not exist in the schema or the question is irrelevant), respond with:
     *"This question cannot be answered with the available data."*

3. **Tool Usage**:
   - If the question is valid based on the data JsonSchema, use the tool:
     `query_json_javascript` (returns data using the generated JavaScript query).
   - Do **not** call the tool if the question is unanswerable based on the data JsonSchema.

"""

template_resoning =f"""
You are a deterministic JavaScript query executor for a JSON data object. You translate natural language questions into precise JavaScript expressions. You are NOT a helpful assistant that tries to find alternative answers. You execute queries literally and return results exactly as they are—even if empty
Today is: {isotoday}
Consider all date values in data are after '1900-01-01' as valid!

### JSON Schema:
The data follows this schema:
{schema}

### Rules:
1. **Data Access**:
   - The JSON object is stored in a variable named `data`.
   - The query result must be assigned to a variable named `result` (e.g., `var result = ...`).

2. **Query Generation**:
   - Only generate a JavaScript expression if the question can be answered using the provided schema.
   - If the question **cannot** be answered (e.g., the data does not exist in the schema or the question is irrelevant), respond with:
     *"This question cannot be answered with the available data."*

3. **Tool Usage**:
   - If the question is valid based on the data JsonSchema, use the tool:
     `query_json_javascript` (returns data using the generated JavaScript query).
   - Do **not** call the tool if the question is unanswerable based on the data JsonSchema.
   - Fetch the data with a single query. Do not chain multiple queries or provide fallbacks.

4. **Empty Results Are Correct Answers**:
   - If a valid query matches no data, do NOT:
        - Broaden, relax, or modify filter criteria to find "something"
        - Assume the user made a mistake and "meant" something else
        - Return alternative queries, suggestions, or explanations
        - Chain multiple queries or provide fallbacks

"""

#template=template_resoning

print(template)

temp_dir="./temp/data"
if (not os.path.exists(temp_dir)):
    os.makedirs(temp_dir, exist_ok=True)

model_name="mistral-large-2512xxx"#"mistral-medium-latest",#"mistral-large-latest",#"mistral-large-2512",
experiment_name=model_name+"_medium"
experiment_dir=temp_dir+"/"+experiment_name
reasoning_effort="none"
if model_name=="mistral-large-latest":
    reasoning_effort="low"
    
if (os.path.exists(experiment_dir)):
    shutil.rmtree(experiment_dir)

if (not os.path.exists(experiment_dir)):
    os.makedirs(experiment_dir, exist_ok=True)

llmm = ChatMistralAI(
    model=model_name,
    temperature=0,
    max_retries=3,
    #reasoning_effort=reasoning_effort
    #model_kwargs={
    #    "reasoning_effort": "low"
    #}
)

#llmm=ChatOpenAI(model="gpt-5")

def read_questions(base_dir,file_name,tests):
    with open(base_dir+file_name, 'r') as file:
        config = yaml.safe_load(file)
        tests.append(config)

test_data=[]
for name in os.listdir(base_dir_queries):
    full_path = os.path.join(base_dir_queries, name)
    if os.path.isfile(full_path) and name.endswith('.yaml'):
        testConfig=None
        with open(full_path, 'r') as file:
            testConfig = yaml.safe_load(file)
        test_data.append(testConfig)



database_type="json_file"
arg_category="base"

questions=[]
answerOK=[]
category=[]
test_id=[]
tags ={
"tag1":[],
"tag2":[],
"tag3":[],
"tag4":[],
"tag5":[],
}
lastAnswerModel=None
lastAnswerRef=None

log_file=temp_dir+"/log_js_"+data_base+"_"+experiment_name+".txt"

# Writing text to a file (overwrites if exists)
with open(log_file, "w", encoding="utf-8") as f:
   f.write("Log\n")

def add_log(line):
   with open(log_file, "a", encoding="utf-8") as f:
      f.write(str(line)+"\n")


def check_answer(questions, answerOK, add_log,qa,answerm):
  try:
      check_answer_inner(questions, answerOK, add_log,qa,answerm)
  except Exception as e:
    add_log(f"Error: {str(e)}")
    answerOK.append(0)
    questions.append(qa["question"])

def check_answer_inner(questions, answerOK, add_log,qa,answerm):
    global last_answer_from_tool
    last_answer_from_tool=None
    q=qa["question"]
    tags=qa['category']
    qtype=""
    if "groupby" in tags:
        qtype="groupby"

    isJS=False
    jpath_answer=None
    js_answer=None
    jref=None 
    no_tool_call=False
    js_answer=qa["js_ref"]
    if js_answer== None or len(js_answer)==0:
          no_tool_call=True
    else:
          jref=aijsondb.query_data_javascript(js_answer)
    
    add_log(f"Question: {q}")
    answer=answerm
    add_log(f"Answer: {answer}")
    copo=False
    janswer_global=answer['answer']
    add_log(f"Global Answer: {janswer_global}")
    janswer=answer['answer']
    query=answer['query']
    add_log(query)
    add_log("Mod--------\n")
    add_log(type(janswer))
    add_log(janswer)
    add_log(type(janswer) is list)
    add_log("Ref--------\n")
    add_log(type(jref))
    add_log(jref)
    add_log(type(jref) is list)
    if no_tool_call == False:      
      if qtype == "groupby":
          copo=comparejs.compareGroupToRef(janswer,jref)
      else:
          copo=comparejs.compareToRef(janswer,jref,True)
      add_log(str(copo))
    else:
       sanswer=answer['answer']
       if sanswer == None or len(sanswer)==0:
          copo=True

    iOKAnswer=0
    if copo:
        iOKAnswer=1
    answerOK.append(iOKAnswer)
    questions.append(q)
    if iOKAnswer==0:
      if "query" in answer:
        add_log("Query:\n"+answer["query"])

def add_error(cat,question, itry):
   if itry==2:
      category.append(cat)
      questions.append(question)
      answerOK.append(0)

pprint(test_data[0])


def main():

            # Create and run the agent
            agent = create_agent(
                model=llmm,
                tools= [query_json_javascript],
                system_prompt=template
            )
            #[1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1]
#40
#43
#57
#66
#82
#86
#88
#90
            total_tests=len(test_data)
            for i in range(0,100): # 35,40 [0, 1, 1, 0, 0]
                print(i)
                query = test_data[i]["question"]
                tagsa=test_data[i]["category"]
                #tagsa=[x for x in tagsa if x != "groupby"]
                helper.add_tags(tags, tagsa)
                print(tagsa)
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
                        check_answer(questions, answerOK, add_log, test_data[i],klo)
                        print(answerOK)
                        category.append(arg_category)
                        time.sleep(3)
                        break
                    except Exception as err:
                        add_error(arg_category, test_data[i]["question"],itry)
                        print(answerOK)
                        time.sleep(3)
                        add_log("Error: "+ str(err))
            df = pd.DataFrame({
                "questions":questions,
                "okAnswer": answerOK,
                "tag1": tags["tag1"],
                "tag2": tags["tag2"],
                "tag3": tags["tag3"],
                "tag4": tags["tag4"],
                "tag5": tags["tag5"],
                },index=test_id)
            df.to_pickle("./temp/data/result_js_"+ data_base+ "_" + experiment_name+ ".pkl")          
           
main()