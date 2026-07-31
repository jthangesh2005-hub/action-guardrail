import json
from pathlib import Path


class Guardrail:

    def __init__(self, policy_file="policies.json"):
        policy_path = Path(__file__).parent / policy_file

        with open(policy_path, "r") as file:
            self.policies = json.load(file)["rules"]

    def evaluate(self, tool_name, data):

        for rule in self.policies:

            if rule["tool"] != tool_name:
                continue

            # Delete Records
            if tool_name == "delete_records":
                if data.get("records", 0) > rule["condition"]["max_records"]:
                    return {
                        "decision": rule["decision"],
                        "message": rule["message"]
                    }

            # Send Email
            elif tool_name == "send_email":
                if data.get("external_email") == rule["condition"]["external_email"]:
                    return {
                        "decision": rule["decision"],
                        "message": rule["message"]
                    }

            # Read File
            elif tool_name == "read_file":
                if rule["condition"]["filename_contains"].lower() in data.get("filename", "").lower():
                    return {
                        "decision": rule["decision"],
                        "message": rule["message"]
                    }

        return {
            "decision": "allow",
            "message": "Action allowed."
        }