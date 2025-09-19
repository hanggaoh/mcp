import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Helper to ensure variables are loaded ---
def get_required_env(var_name: str) -> str:
    """Gets an environment variable, raising an error if it's not set."""
    value = os.getenv(var_name)
    if value is None:
        raise ValueError(f"Missing required environment variable: {var_name}")
    return value

# Jira Configuration
JIRA_DOMAIN = get_required_env("JIRA_DOMAIN")
JIRA_EMAIL = get_required_env("JIRA_EMAIL")
JIRA_API_TOKEN = get_required_env("JIRA_API_TOKEN")
JIRA_AUTH = (JIRA_EMAIL, JIRA_API_TOKEN)

# Bitbucket Configuration
BITBUCKET_USERNAME = get_required_env("BITBUCKET_USERNAME")
BITBUCKET_APP_PASSWORD = get_required_env("BITBUCKET_APP_PASSWORD")
BITBUCKET_WORKSPACE = get_required_env("BITBUCKET_WORKSPACE")
BITBUCKET_REPO_SLUG = get_required_env("BITBUCKET_REPO_SLUG")
BITBUCKET_AUTH = (BITBUCKET_USERNAME, BITBUCKET_APP_PASSWORD)

# Anthropic API Key
ANTHROPIC_API_KEY = get_required_env("ANTHROPIC_API_KEY")

# Model Configuration
CLAUDE_VISION_MODEL = os.getenv("CLAUDE_VISION_MODEL", "claude-3-sonnet-20240229")
CLAUDE_TEXT_MODEL = os.getenv("CLAUDE_TEXT_MODEL", "claude-3-sonnet-20240229")