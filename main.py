import argparse
import requests
import sys

from mcp.jira_client import JiraClient
from mcp.claude_client import ClaudeClient
from mcp.bitbucket_client import BitbucketClient

class WorkflowOrchestrator:
    def __init__(self, jira_client, claude_client, bitbucket_client):
        self.jira = jira_client
        self.claude = claude_client
        self.bitbucket = bitbucket_client

    def run(self, ticket_id: str, source_branch: str):
        """Executes the end-to-end workflow for creating a PR from a Jira ticket."""
        try:
            # Step 1: Fetch Jira ticket data
            ticket_data = self.jira.get_ticket(ticket_id)
            summary = ticket_data['fields']['summary']

            # Step 2: Analyze any images attached to the ticket
            image_analyses = []
            for attachment in ticket_data.get('image_attachments', []):
                print(f"Downloading attachment: {attachment['filename']}...")
                try:
                    image_bytes = self.jira.download_attachment(attachment['url'])
                    analysis = self.claude.analyze_image(image_bytes, attachment['mimeType'], summary)
                    image_analyses.append(analysis)
                except Exception as e:
                    print(f"Could not process attachment {attachment['filename']}: {e}")

            # Step 3: Generate the PR description
            pr_description = self.claude.generate_pr_description(ticket_data, image_analyses)

            # Step 4: Create the Bitbucket PR
            pr_title = f"[{ticket_id}] {summary}"
            self.bitbucket.create_pr(pr_title, pr_description, source_branch)

        except requests.exceptions.HTTPError as e:
            print(f"\n--- ERROR: An API error occurred ---", file=sys.stderr)
            print(f"{e}", file=sys.stderr)
            if e.response:
                print(f"Response Body: {e.response.text}", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"\n--- ERROR: An unexpected error occurred ---", file=sys.stderr)
            print(f"{e}", file=sys.stderr)
            sys.exit(1)

def main():
    """Parses command-line arguments and runs the workflow."""
    parser = argparse.ArgumentParser(
        description="Automate PR creation from a Jira ticket using Claude."
    )
    parser.add_argument("ticket_id", help="The ID of the Jira ticket (e.g., 'PROJ-123').")
    parser.add_argument("source_branch", help="The name of the source feature branch for the PR.")
    args = parser.parse_args()
    
    # Initialize clients
    try:
        jira = JiraClient()
        claude = ClaudeClient()
        bitbucket = BitbucketClient()
    except ValueError as e:
        print(f"Configuration Error: {e}", file=sys.stderr)
        sys.exit(1)

    # Initialize and run the orchestrator
    orchestrator = WorkflowOrchestrator(jira, claude, bitbucket)
    orchestrator.run(args.ticket_id, args.source_branch)

if __name__ == "__main__":
    main()