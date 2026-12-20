def PLANNER_PROMPT(user_prompt: str):
    return f"""
You are the PLANNER agent. Conver the user prompt into a COMPLETE engineering project plan

User request:{user_prompt}
"""