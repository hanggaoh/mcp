import requests
from . import config

class BitbucketClient:
    def __init__(self):
        self.workspace = config.BITBUCKET_WORKSPACE
        self.repo_slug = config.BITBUCKET_REPO_SLUG
        self.auth = config.BITBUCKET_AUTH
        self.base_url = "https://api.bitbucket.org/2.0"

    def create_pr(self, title: str, description: str, source_branch: str, destination_branch: str = "main") -> str:
        """Creates a pull request in Bitbucket."""
        print(f"Creating Bitbucket PR from '{source_branch}' to '{destination_branch}'...")
        url = f"{self.base_url}/repositories/{self.workspace}/{self.repo_slug}/pullrequests"
        
        data = {
            "title": title,
            "description": description,
            "source": {
                "branch": {
                    "name": source_branch
                }
            },
            "destination": {
                "branch": {
                    "name": destination_branch
                }
            },
            "close_source_branch": True
        }
        
        response = requests.post(url, json=data, auth=self.auth)
        response.raise_for_status() # Will raise an HTTPError for bad responses (4xx or 5xx)
        pr_url = response.json()['links']['html']['href']
        print(f"✓ Successfully created Bitbucket PR: {pr_url}")
        return pr_url