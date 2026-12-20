from prompts import *
from states import *
from tools import *
from dotenv import load_dotenv
from langchain_groq import ChatGroq 

from langgraph.constants import END
from langgraph.graph import StateGraph 
from langchain.agents import create_agent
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

def coder_agent(state: dict):
    coder_state = state.get('coder_state')
    if coder_state is None:
        coder_state = CoderState(task_plan=state['architecture'])
    
    implementation_steps = coder_state.task_plan.implementation_steps
    step_idx = coder_state.current_step_idx 
    current_step = implementation_steps[step_idx]
    
    if step_idx >= len(implementation_steps):
        return {"coder_state": coder_state, "status": "DONE"}
    
    existing_content = read_file.run(current_step.filepath)
    
    user_prompt = (
        f"Task: {current_step.task_description}\n"
        f"File: {current_step.filepath}\n"    
        f"Existing content:\n{existing_content}\n"
        "User write_file(path, content) to save your changes."
    )
    sys_prompt = CODER_PROMPT()

    coder_tools = [write_file, read_file, get_current_directory, list_files, run_cmd]
    react_agent = create_agent(llm, coder_tools)
    
    react_agent.invoke({"messages": [{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}]})
    coder_state.current_step_idx += 1

    return {"coder_state": coder_state}


    
graph = StateGraph(dict)
graph.add_node("planner", planner_agent)
graph.add_node('architect', architect_agent)
graph.add_node('coder', coder_agent)
graph.add_edge(start_key='planner', end_key='architect')
graph.add_edge(start_key='architect', end_key='coder')
graph.add_conditional_edges(
    'coder',
    lambda s: "END" if s.get("status") == "DONE" else "coder",
    {"END": END, "coder":"coder"}
)
graph.set_entry_point("planner")

agent = graph.compile() 

if __name__ == '__main__':

    user_prompt = "create a simple calculator application"
    result = agent.invoke(input={'user_prompt': user_prompt}, 
                          config={"recursion_limit": 100})
    print(result)








