# codegen_agent.py

import os
from claude_client import ClaudeClient

class CodegenAgent:
    def __init__(self):
        self.claude = ClaudeClient()

    def write_files(self, plan: dict, spec: dict | None = None, project_root: str = "generated_project"):
        """
        Uses ClaudeClient to generate file contents from the plan,
        then writes them to disk.
        """
        os.makedirs(project_root, exist_ok=True)

        # Step 1: ask ClaudeClient for actual file contents
        # code_response = self.claude.generate_code(plan, spec)
        # files = code_response.get("files", {})

        for filename, description in plan["files"].items():
            mini_plan = {
                "files": {
                    filename: description
                }
            }

            code_response = self.claude.generate_code(filename, description, mini_plan, spec)
            
            file_path = os.path.join(project_root, filename)
            # Ensure directories exist (important for nested paths)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, "w") as f:
                f.write(code_response)

        return {"status": "success", "project_root": project_root, "files": list(plan["files"].keys())}