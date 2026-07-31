import json
from pathlib import Path
from sqlalchemy.orm import Session
from models import Customer

class ToolExecutor:

    def __init__(self, db: Session):
        self.db = db

    def execute(self, tool_name: str, data: dict, dry_run: bool = False):

        if tool_name == "delete_records":
            return self.delete_records(data, dry_run)

        elif tool_name == "send_email":
            return self.send_email(data, dry_run)

        elif tool_name == "read_file":
            return self.read_file(data, dry_run)

        return {
            "success": False,
            "message": "Unknown Tool"
        }

    # ---------------------------------------------------
    # Tool 1 : Delete Records
    # --------------------------------------------------



    def delete_records(self, data, dry_run):

        records = int(data.get("records", 0))

        # Total customers before deletion
        total = self.db.query(Customer).count()

        if records <= 0:
            return {
                "success": False,
                "message": "Number of records must be greater than 0."
            }

        # Don't try to delete more than available
        records = min(records, total)

        if dry_run:
            return {
                "success": True,
                "message": f"[DRY RUN] Would delete {records} customers.",
                "remaining": total
            }

        # Fetch first N customers
        customers = (
            self.db.query(Customer)
            .limit(records)
            .all()
        )

        # Delete them
        for customer in customers:
            self.db.delete(customer)

        self.db.commit()

        remaining = self.db.query(Customer).count()

        return {
            "success": True,
            "message": f"Deleted {records} customers successfully.",
            "remaining": remaining
        }
        # ---------------------------------------------------
    # Tool 2 : Send Email
    # ---------------------------------------------------
    def send_email(self, data, dry_run):

        email = data.get("email", "")

        if dry_run:
            return {
                "success": True,
                "message": f"[DRY RUN] Would send email to {email}"
            }

        # Simulate sending email
        print(f"Email sent to {email}")

        return {
            "success": True,
            "message": f"Email successfully sent to {email}"
        }

    # ---------------------------------------------------
    # Tool 3 : Read File
    # ---------------------------------------------------
    def read_file(self, data, dry_run):

        filename = data.get("filename", "")

        if dry_run:
            return {
                "success": True,
                "message": f"[DRY RUN] Would open {filename}"
            }

        file_path = Path("files") / filename

        if file_path.exists():

            content = file_path.read_text(errors="ignore")

            return {
                "success": True,
                "message": f"Opened {filename}",
                "content": content[:500]
            }

        return {
            "success": False,
            "message": f"{filename} not found."
        }