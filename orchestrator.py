from intent_agent import IntentAgent
from planning_agent import PlanningAgent
from codegen_agent import CodegenAgent
from test_runner_agent import TestRunnerAgent
from fix_agent import FixAgent
from gitops_agent import GitOpsAgent
from testgen_agent import TestGenAgent
import os, subprocess, time

timer = 5

class Orchestrator:
    def __init__(self):
        print("Raminder's Software Factory initialized.")
        self.intent_agent = IntentAgent()
        self.planning_agent = PlanningAgent()
        self.codegen_agent = CodegenAgent()
        self.test_runner = TestRunnerAgent()
        self.fix_agent = FixAgent()
        self.gitops_agent = GitOpsAgent()
        self.testgen_agent = TestGenAgent()

    def run(self, user_input: str):
        print(f"STAGE 1 Received request: {user_input}")
        time.sleep(timer)

        # Step 2: Intent Agent
        print("STAGE 2 INTENT CREATION")
        spec = self.intent_agent.parse(user_input)
        print("Intent Agent Output:", spec)
        time.sleep(timer)

        # Step 3: Planning Agent
        print("STAGE 3 GENERATE PLAN")
        plan = self.planning_agent.create_plan(spec)
        print("Planning Agent Output:", plan)
        time.sleep(timer)

        # Step 4: Codegen Agent
        print("STAGE 4 CODE GEN using the PLAN")
        result = self.codegen_agent.write_files(plan)
        project_root = result["project_root"]
        print("Codegen Agent Output:", result)
        time.sleep(timer)

        # step 5: generate a test plan
        print("STAGE 5 TEST PLAN GENERATION using the code gen plan")
        test_plan = self.planning_agent.create_test_plan(plan)
        time.sleep(timer)

        print("STAGE 6 WRITE TEST FILES FOR PYTEST")
        testgen_result = self.testgen_agent.write_files(test_plan)
        print("Testgen Agent Output:", testgen_result)
        time.sleep(timer)

        print("STAGE 7 INSTALL REQUIREMENTS")
        req_path = os.path.join(project_root, "requirements.txt")
        if os.path.exists(req_path):
            subprocess.run(["pip", "install", "-r", req_path], check=False)
        time.sleep(timer)
            
        print("STAGE 8 RUN PYTEST")
        test_results = self.test_runner.run_tests(result["project_root"])
        print("Test Runner Output:", test_results)
        time.sleep(timer)

        # Fix Loop (stub)
        print("STAGE 9 FIX ISSUES")
        MAX_FIX_ATTEMPTS = 5
        attempt = 0
        print(f"return code is {test_results["returncode"]}")
        if test_results["returncode"] != 5:
            while test_results["returncode"] != 0 and attempt < MAX_FIX_ATTEMPTS:
                print(f"Fix attempt {attempt + 1}")

                fix_result = self.fix_agent.attempt_fix(test_results, project_root)
                print("Fix Attempt:", fix_result)

                # Re-run tests
                test_results = self.test_runner.run_tests(project_root)
                print("Post-Fix Test Results:", test_results)

                attempt += 1

        if (test_results["returncode"] == 0 or test_results["returncode"] == 5):
            print("All tests passed!")
        else:
            print("Tests still failing after max attempts.")
            print("Exiting.....")
            exit(1)
        time.sleep(timer)

        # GitOps: init + commit
        print("STAGE 10 GIT ADD COMMIT and PUSH")
        init_result = self.gitops_agent.init_repo(project_root)
        print("Git Init:", init_result)

        remote_url = "https://github.com/raminderis/hello_factory.git"
        remote_result = self.gitops_agent.set_remote(project_root, remote_url)
        print("Git Remote:", remote_result)

        commit_result = self.gitops_agent.commit_all(project_root, "AI: initial commit")
        print("Git Commit:", commit_result)

        # # Optional push (stub)
        # push_result = self.gitops_agent.push_stub(project_root)
        # print("Git STUB Push:", push_result)

        # Real push
        push_result = self.gitops_agent.push(project_root)
        print("Git REAL Push:", push_result)

        time.sleep(timer)

        print("SOFTWARE FACTORY driven PIPELINE SUCCESSFULLY complete.")

if __name__ == "__main__":
    orch = Orchestrator()
    # receive user prompt
    user_prompt = input("Enter your request: ")
    # orch.run("Create an app which takes two integers and returns the difference between them.")
    orch.run(user_prompt)