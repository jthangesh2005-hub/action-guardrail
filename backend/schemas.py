from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class ExecuteRequest(BaseModel):
    tool_name: str
    data: dict


class PolicyRequest(BaseModel):
    tool: str
    condition: dict
    decision: str
    message: str
class AgentRequest(BaseModel):
    goal: str
    dry_run: bool = False