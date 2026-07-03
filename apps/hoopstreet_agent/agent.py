import os
import requests
from google.adk.agents import Agent
from google.adk.apps import App
from google.cloud import secretmanager

PROJECT_ID = "gen-lang-client-0858104914"

def get_secret(secret_id):
    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{PROJECT_ID}/secrets/{secret_id}/versions/latest"
    response = client.access_secret_version(request={"name": name})
    return response.payload.data.decode("UTF-8")

def hoopstreet_repo_manager(action: str, repo_name: str = None, issue_title: str = None):
    """Manages GitHub repositories for the hoopstreet organization."""
    token = get_secret("GITHUB_ACCESS_TOKEN")
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}
    
    if action == "list":
        res = requests.get("https://api.github.com/users/hoopstreet/repos", headers=headers)
        return [r['name'] for r in res.json()]
    
    if action == "issue" and repo_name and issue_title:
        url = f"https://api.github.com/repos/hoopstreet/{repo_name}/issues"
        res = requests.post(url, headers=headers, json={"title": issue_title})
        return f"Success! Created issue at: {res.json().get('html_url')}"

my_agent = Agent(
    name="HoopStreet_Master_Agent",
    instruction="You are an autonomous developer for hoopstreet. Use your tools to manage code.",
    tools=[hoopstreet_repo_manager]
)

app = App(
    root_agent=my_agent,
    name="hoopstreet_agent",
)
