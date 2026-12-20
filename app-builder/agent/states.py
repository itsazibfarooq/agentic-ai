from pydantic import BaseModel, Field, ConfigDict
from typing import Optional 

class File(BaseModel):
    path: str = Field(description="The path to the file to be created or modified")
    purpose: str = Field(description="The purpose of the file, e.g. 'main application logic', 'data preprocessing module', 'model training file', 'inference file', etc.")

class Plan(BaseModel):
    name: str = Field(description="The name of app to be built")
    description: str = Field(description="A oneline description of the app to be build, e.g. 'A web application for managing personal finances'")
    techstack: str = Field(description="The tech stack to be used for the app, e.g. 'Python', 'javascript', 'react', 'flask', etc.")
    features: list[str] = Field(description="A list of features that the app should ahve, e.g. 'user authentication', 'data visualization', etc")
    files: list[File] = Field(description="A list of files to be created, each with a 'path' and 'purpose'")
    
class ImplementationTask(BaseModel):
    filepath: str = Field(description="Path of the file to be created or modified")
    task_description: str = Field(description="A detailed description of the task to be performed on the file, e.g. 'add user authentication', 'implement data processing logic', 'write training script', etc.")

class TaskPlan(BaseModel):
    implementation_steps: list[ImplementationTask] = Field(description="A list of steps to be taken to implement the task")
    model_config = ConfigDict(extra='allow')

class CoderState(BaseModel):
    task_plan: TaskPlan = Field(description="The plan for the task to be implemented")
    current_step_idx: int = Field(0, description="index of the current step in the implementation steps")
    current_file_content: Optional[str] = Field(None, description="Content of the file currently being created or edited")