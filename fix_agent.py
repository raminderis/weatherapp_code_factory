# fix_agent.py

import os, json
from claude_client import ClaudeClient


class FixAgent:
    """
    Fix failing tests by asking Claude to rewrite project files.
    """

    def __init__(self):
        self.claude = ClaudeClient()

    def _parse_file_blocks(self, text: str) -> dict:
        """
        Parse blocks like:

        === file.py ===
        <content>
        === other.py ===
        <content>
        """
        files = {}
        current_file = None
        buffer = []

        for line in text.splitlines():
            if line.startswith("===") and line.endswith("==="):
                # Save previous file
                if current_file and buffer:
                    files[current_file] = "\n".join(buffer).strip()
                    buffer = []

                current_file = line.strip("= ").strip()
            else:
                buffer.append(line)

        # Save last file
        if current_file and buffer:
            files[current_file] = "\n".join(buffer).strip()

        return files

    def attempt_fix(self, test_results: dict, project_root: str) -> dict:
        if test_results["returncode"] == 0:
            return {"fixed": False, "reason": "tests passed"}

        # 1. Read all project files (relative paths)
        project_files = {}
        for root, _, files in os.walk(project_root):
            for file in files:
                if file.endswith(".py"):
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, project_root)
                    with open(full_path, "r") as f:
                        project_files[rel_path] = f.read()

        # 2. Build prompt
        prompt = f"""
The tests failed. Here is the pytest output:

{test_results["stderr"]}

Here are the current project files:

{json.dumps(project_files, indent=2)}

Fix the code so that all tests pass.

For EACH file that needs to be changed:
- Return the full corrected file contents
- Return them in this format:

=== filename.py ===
<full file contents>

=== another_file.py ===
<full file contents>

Do NOT wrap anything in JSON.
Do NOT use code fences.
Do NOT add commentary.

IMPORTANT:
- Every file you return MUST be syntactically valid Python.
- Do NOT return incomplete statements (e.g., "for x in").
- Do NOT leave blocks unfinished.
- Ensure all loops, functions, and classes are complete.
- Ensure the file can be imported without syntax errors.
"""

        # 3. Ask Claude to fix the code
        raw = self.claude.fix_code(prompt)
        clean = self.claude._strip_fences(raw)

        # 4. Parse the "=== filename ===" blocks
        updated_files = self._parse_file_blocks(clean)

        # 5. Write updated files
        for rel_path, new_content in updated_files.items():
            full_path = os.path.join(project_root, rel_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w") as f:
                f.write(new_content)

        return {"fixed": True, "updated_files": list(updated_files.keys())}