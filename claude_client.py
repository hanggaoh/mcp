import base64
import anthropic
from typing import Dict, Any, List
from . import config
class ClaudeClient:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        self.vision_model = config.CLAUDE_VISION_MODEL
        self.text_model = config.CLAUDE_TEXT_MODEL

    def analyze_image(self, image_bytes: bytes, mime_type: str, ticket_summary: str) -> str:
        """Uses Claude to analyze an image from the Jira ticket."""
        print(f"Analyzing image with Claude...")
        image_media_type = mime_type
        image_data = base64.b64encode(image_bytes).decode("utf-8")

        try:
            message = self.client.messages.create(
                model=self.vision_model,
                max_tokens=1024,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": image_media_type,
                                    "data": image_data,
                                },
                            },
                            {
                                "type": "text",
                                "text": f"This image is from a Jira ticket titled '{ticket_summary}'. Describe what this image shows in the context of a software development task. Be concise and clear."
                            }
                        ],
                    }
                ],
            )
            print("✓ Image analysis complete.")
            return message.content[0].text
        except Exception as e:
            print(f"Error analyzing image with Claude: {e}")
            return "Could not analyze image."

    def generate_pr_description(self, ticket_data: Dict[str, Any], image_analyses: List[str]) -> str:
        """Generates a pull request description using Claude."""
        print("Generating PR description with Claude...")
        summary = ticket_data['fields']['summary']
        # This is Atlassian Document Format. A simple text conversion for demonstration.
        description_nodes = ticket_data['fields'].get('description', {}).get('content', [])
        description_text = "\n".join([p['content'][0]['text'] for p in description_nodes if p['type'] == 'paragraph' and p.get('content')])
        labels = ", ".join(ticket_data['fields']['labels'])

        image_section = ""
        if image_analyses:
            image_section = "### Visual Context\n\n" + "\n".join(f"- {analysis}" for analysis in image_analyses)

        prompt = f"""
        Please generate a clear and concise pull request description in Markdown format based on the following Jira ticket information.

        **Jira Ticket:** {ticket_data['key']}
        **Title:** {summary}
        **Labels:** {labels}

        **Ticket Description:**
        ---
        {description_text}
        ---

        **Analysis of Attached Images:**
        ---
        {image_section if image_section else "No images were attached or analyzed."}
        ---

        Based on all the above, create a PR description that includes:
        1. A "## Description" section summarizing the ticket's goal.
        2. A "## Changes" section with a bulleted list of likely changes (infer these from the description).
        3. A "## Related Ticket" section with a link to the Jira ticket.
        """

        message = self.client.messages.create(
            model=self.text_model,
            max_tokens=2048,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        print("✓ PR description generated.")
        return message.content[0].text