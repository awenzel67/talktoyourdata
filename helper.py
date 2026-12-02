import os
import pickle
import json
from langchain.messages import ToolMessage

def add_tags(tags,qtags):
    for i in range(0,5):
      key="tag"+str(i+1)
      if i < len(qtags):
          tags[key].append(qtags[i])
      else:
          tags[key].append(None)

def load_test_result_if_exists(experiment_dir,idQuestion):
    result_file=experiment_dir+"/ex_"+idQuestion+".pkl"
    if os.path.exists(result_file):
        with open(result_file, 'rb') as file:
            df = pickle.load(file)
            return df
    return None

def save_test_result(experiment_dir, idQuestion, result_data):
    result_file=experiment_dir+"/ex_"+idQuestion+".pkl"
    with open(result_file, 'wb') as file:
        pickle.dump(result_data, file)
    return None

def object_or_json(value):
    if not type(value) is str:
        return value;
    else:
        try:
            return json.loads(value)
        except:
            return value


def checkAgentCall(output):
    try:
        if len(output['messages'])>=4 and type(output['messages'][-2]) is ToolMessage:
            aiMessage=output["messages"][-1]
            modelAnswer=""
            if aiMessage != None and hasattr(aiMessage, 'content') and aiMessage.content is not None:
                if type(aiMessage.content) == str:
                    modelAnswer=aiMessage.content.strip()
                elif type(aiMessage.content) == list:
                    modelAnswer=json.dumps(aiMessage.content)
                else:
                    modelAnswer=f"Error:{str(aiMessage.content)}"
            else:
                modelAnswer="No data!"
            return{
                "firstTry":len(output['messages'])==4,
                "isOk": type(output['messages'][-2]) is ToolMessage,
                #"answer": output['messages'][-2].content,
                "answer": object_or_json(output['messages'][-2].content),
                "query" : output['messages'][-3].tool_calls[0]['args']['query'],
                "modelAnswer": modelAnswer
            }
        else:
            return {
             "firstTry": True,
             "isOk": False,
             "answer": "",
             "query" : "",
             "modelAnswer": ""
           }
    except Exception as e:
        return {
             "firstTry": True,
             "isOk": False,
             "answer": "",
             "query" : "",
             "modelAnswer": f"Error: {str(e)}"
           } 