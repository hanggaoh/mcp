import requests
from typing import Dict, Any
from . import config

class JiraClient:
    def __init__(self):
        self.domain = config.JIRA_DOMAIN
        self.auth = config.JIRA_AUTH
        self.base_url = f"https://{self.domain}/rest/api/3"

    def get_ticket(self, ticket_id: str) -> Dict[str, Any]:
        """Fetches ticket details from Jira."""
        print(f"Fetching Jira ticket: {ticket_id}...")
        url = f"{self.base_url}/issue/{ticket_id}"
        headers = {"Accept": "application/json"}

        try:
            response = requests.get(url, headers=headers, auth=self.auth)
            response.raise_for_status()
            ticket_data = response.json()

            # Extracting image attachments
            attachments = []
            if 'attachment' in ticket_data['fields'] and ticket_data['fields']['attachment']:
                for attachment in ticket_data['fields']['attachment']:
                    if 'image' in attachment['mimeType']:
                        attachments.append({
                            "filename": attachment['filename'],
                            "url": attachment['content'],
                            "mimeType": attachment['mimeType']
                        })
            ticket_data['image_attachments'] = attachments
            print("✓ Jira ticket details and attachments fetched.")
            return ticket_data
        except requests.exceptions.HTTPError as e:
            print(f"Error fetching Jira ticket {ticket_id}: {e}")
            if e.response:
                print(f"Response Body: {e.response.text}")
            raise

    def download_attachment(self, url: str) -> bytes:
        """Downloads an attachment file from a Jira URL."""
        headers = {"Accept": "*/*"}
        try:
            response = requests.get(url, headers=headers, auth=self.auth, stream=True)
            response.raise_for_status()
            return response.content
        except requests.exceptions.HTTPError as e:
            print(f"Error downloading Jira attachment from {url}: {e}")
            raise