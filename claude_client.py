# claude_client.py
# claude_client.py

import anthropic
import json
import os, re

class ClaudeClient:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model = "claude-sonnet-4-5"

    def generate_plan(self, spec: dict) -> dict:
        """
        Ask Claude to generate a real project plan.
        """
        prompt = self._build_prompt(spec)
        print(f"plan prompt is {prompt}")
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        print(f"response back from claude : {response}")
        # Claude returns text — you parse JSON out of it
        return self._parse_plan(response.content[0].text)

    def generate_test_plan(self, plan: dict) -> dict:
        """
        Ask Claude to generate a real project test plan.
        """
        prompt = self._build_test_prompt(plan)
        print(f"Test plan prompt is {prompt}")
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        print(f"response back from claude : {response}")
        # Claude returns text — you parse JSON out of it
        return self._parse_plan(response.content[0].text)

    def _build_prompt(self, spec: dict) -> str:
        return f"""
            You are a planning agent. Create a file plan for this project.

            Project spec (JSON):
            {spec}

            Return ONLY valid JSON in this format and Do NOT wrap it in code fences. Do NOT add explanations or commentary. The JSON MUST be valid and must end with a closing brace.
            {{
            "files": {{
                "path/to/file.py": "description of file",
                "another/file.py": "description"
            }}
            }}
        """

    def _build_test_prompt(self, plan: dict) -> str:
        return f"""
You are a Test Planning Agent. Create a test file plan for this project.

Project plan (JSON):
{plan}

Your task:
- Analyze the entire project plan.
- Identify the most important behaviors, endpoints, utilities, and logic that require testing.
- Produce a small, meaningful set of pytest test files.
- Each test file should focus on a coherent area of functionality.

Return ONLY valid JSON in this exact format.
Do NOT wrap the JSON in code fences.
Do NOT add explanations or commentary.
The JSON MUST be valid and must end with a closing brace.

{{
  "tests": {{
    "test_example.py": "description of what this test file will cover",
    "test_another.py": "description of what this test file will cover"
  }}
}}
"""
    def _strip_fences(self, text: str) -> str:
        lines = text.splitlines()

        # Remove first line if it starts with ```
        if lines and lines[0].strip().startswith("```"):
            lines = lines[1:]

        # Remove last line if it starts with ```
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]

        return "\n".join(lines).strip()
        
    def _parse_plan(self, text: str) -> dict:
        # Find the first JSON object in the text
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise ValueError("No JSON object found in Claude response")

        json_str = match.group(0)
        print(f"join str is. {json_str}")
        return json.loads(json_str)

    def _extract_json(self, text: str) -> dict:
        text = text.replace("```json", "").replace("```", "")

        # find all candidate blocks
        # candidates = re.findall(r"\{.*?\}", text, re.DOTALL)
        match = re.search(r"\{.*?\}", text, re.DOTALL)
        if not match:
            raise ValueError("No JSON found in Claude response")
        print(f" the text is this that comes from claude: {text}")
        return json.loads(match.group(0))

    def generate_code(self, filename: str, description: str, plan: dict, spec: dict | None = None) -> str:
        """
        Ask Claude to generate real file contents for each file in the plan.
        """

        prompt = f"""
You are a code generation agent.

Here is the project plan (JSON):
{plan}

Here is the project specification (JSON):
{spec}

You will now generate ONE file from the plan.

File to generate:
{filename}

File description:
{description}

Instructions:
- Return ONLY the full contents of this file.
- Do NOT wrap the output in JSON.
- Do NOT wrap the output in code fences.
- Do NOT include explanations, comments, or prose outside the file.
- Output must be exactly the file contents as plain text.
"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )

        # # Extract JSON from Claude's response
        # return self._extract_json(response.content[0].text)
        # Return raw code, no JSON parsing
        raw = response.content[0].text.strip()
        clean = self._strip_fences(raw)
        return clean

        # return response.content[0].text.strip()

    def generate_test(self, filename: str, description: str, test_plan: dict, spec: dict | None = None) -> str:
        """
        Generate a pytest test file using Claude.
        Returns raw test code (no JSON, no fences).
        """

        prompt = f"""
You are a test generation agent. Generate a complete pytest test file.

Here is the test plan (JSON):
{test_plan}

Here is the project specification (JSON):
{spec}

File to generate:
{filename}

Test description:
{description}

Instructions:
- Generate a full pytest test file.
- Use pytest style (no unittest.TestCase).
- Include fixtures when appropriate.
- Include mocks when needed.
- Return ONLY the full contents of the test file.
- Do NOT wrap in JSON.
- Do NOT wrap in code fences.
- Do NOT include explanations.
"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )

        # return response.content[0].text.strip()
        raw = response.content[0].text.strip()
        clean = self._strip_fences(raw)
        return clean

    def fix_code(self, prompt: str) -> dict:
        """
        Ask Claude to generate real file contents for each file in the prompt.
        """

        response = self.client.messages.create(
            model=self.model,
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )

        # Extract JSON from Claude's response
        raw = response.content[0].text.strip()
        clean = self._strip_fences(raw)
        return clean