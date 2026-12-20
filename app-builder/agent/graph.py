from prompts import *
from states import *
from dotenv import load_dotenv
from langchain_groq import ChatGroq 

from langgraph.constants import END
from langgraph.graph import StateGraph 
from langchain_core.globals import set_verbose, set_debug 

set_debug(True)
set_verbose(True)

load_dotenv()
llm = ChatGroq(model="openai/gpt-oss-120b")

def planner_agent(state: dict):
    user_prompt = state['user_prompt'] 
    resp = llm.with_structured_output(Plan).invoke(PLANNER_PROMPT(user_prompt))
    return {'plan': resp} 

def architect_agent(state: dict):
    plan = state['plan']
    resp = llm.with_structured_output(TaskPlan).invoke(ARCHITECT_PROMPT(plan))
    if resp is None:
        raise ValueError('Architecture returned None')
    resp.plan = plan
    return {'architecture': resp}

graph = StateGraph(dict)
graph.add_node("planner", planner_agent)
graph.add_node('architect', architect_agent)
graph.add_edge(start_key='planner', end_key='architect')
graph.set_entry_point("planner")

agent = graph.compile() 

user_prompt = "create a calculator application"
result = agent.invoke({'user_prompt': user_prompt})
print(result)





