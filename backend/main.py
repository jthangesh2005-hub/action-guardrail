from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
import json
from pathlib import Path
from database import Base, engine, get_db
from models import AuditLog, PendingRequest
from schemas import LoginRequest, ExecuteRequest, AgentRequest
from guardrail import Guardrail
from agent import ActionAgent
from tools import ToolExecutor
app = FastAPI(title="Action Guardrail")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Create database tables
Base.metadata.create_all(bind=engine)

# Load guardrail policies
guardrail = Guardrail()
agent = ActionAgent()

# ----------------------
# Login API
# ----------------------
@app.post("/login")
def login(request: LoginRequest):

    if request.username == "admin" and request.password == "admin123":
        return {"role": "admin"}

    if request.username == "reviewer" and request.password == "review123":
        return {"role": "reviewer"}

    raise HTTPException(status_code=401, detail="Invalid credentials")


# ----------------------
# Get Policies
# ----------------------
@app.get("/policies")
def get_policies():
    policy_path = Path(__file__).parent / "policies.json"

    with open(policy_path, "r") as file:
        return json.load(file)

# ----------------------
# AI Agent
# ----------------------
@app.post("/agent")
def run_agent(request: AgentRequest, db: Session = Depends(get_db)):

    # Step 1: Agent decides which tool to use
    agent_decision = agent.decide(request.goal)

    tool_name = agent_decision["tool_name"]
    data = agent_decision["data"]

    # Unknown goal
    if tool_name == "unknown":
        return {
            "agent_decision": agent_decision,
            "decision": "block",
            "message": "Agent could not determine which tool to use."
        }

    # Step 2: Guardrail evaluates the tool request
    result = guardrail.evaluate(tool_name, data)

    # Step 3: Save audit log
    log = AuditLog(
        tool_name=tool_name,
        action=json.dumps(data),
        decision=result["decision"]
    )

    db.add(log)

    # Step 4: Human approval required
    if result["decision"] == "require_hitl":

        pending = PendingRequest(
            tool_name=tool_name,
            action=json.dumps(data)
        )

        db.add(pending)
        db.commit()

        return {
            "agent_decision": agent_decision,
            "decision": result["decision"],
            "message": result["message"]
        }

    # Step 5: Blocked
    if result["decision"] == "block":

        db.commit()

        return {
            "agent_decision": agent_decision,
            "decision": result["decision"],
            "message": result["message"]
        }

    # Step 6: Execute the tool
    executor = ToolExecutor(db)

    execution = executor.execute(
        tool_name,
        data,
        request.dry_run
    )

    db.commit()

    """    return {
        "agent_decision": agent_decision,
        "decision": result["decision"],
        "message": execution["message"]
    }"""
    return {
    "agent_decision": agent_decision,
    "decision": result["decision"],
    "message": execution["message"],
    "content": execution.get("content")
    }
# ----------------------
# Execute Action
# ----------------------
@app.post("/execute")
def execute_action(request: ExecuteRequest, db: Session = Depends(get_db)):

    result = guardrail.evaluate(request.tool_name, request.data)

    # Save audit log
    log = AuditLog(
        tool_name=request.tool_name,
        action=json.dumps(request.data),
        decision=result["decision"]
    )

    db.add(log)

    # If human approval is needed
    if result["decision"] == "require_hitl":

        pending = PendingRequest(
            tool_name=request.tool_name,
        
            action=json.dumps(request.data)
        )

        db.add(pending)

    db.commit()

    return result


# ----------------------
# Audit Logs
# ----------------------
@app.get("/audit_logs")
def audit_logs(db: Session = Depends(get_db)):
    return db.query(AuditLog).all()


# ----------------------
# Pending Requests
# ----------------------
@app.get("/pending_requests")
def pending_requests(db: Session = Depends(get_db)):
    return db.query(PendingRequest).filter(
        PendingRequest.status == "Pending"
    ).all()


# ----------------------
# Approve Request
# ----------------------
@app.post("/approve/{request_id}")
def approve_request(request_id: int, db: Session = Depends(get_db)):

    request = db.query(PendingRequest).filter(
        PendingRequest.id == request_id
    ).first()

    if not request:
        raise HTTPException(status_code=404, detail="Request not found")

    request.status = "Approved"

    db.commit()

    return {"message": "Request approved"}


# ----------------------
# Reject Request
# ----------------------
@app.post("/reject/{request_id}")
def reject_request(request_id: int, db: Session = Depends(get_db)):

    request = db.query(PendingRequest).filter(
        PendingRequest.id == request_id
    ).first()

    if not request:
        raise HTTPException(status_code=404, detail="Request not found")

    request.status = "Rejected"

    db.commit()

    return {"message": "Request rejected"}
@app.get("/")
def root():
    return {
        "message": "Action Guardrail API is running successfully."
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }