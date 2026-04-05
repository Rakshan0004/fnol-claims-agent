import os
from anthropic import Anthropic
from prompts import REASONING_PROMPT_TEMPLATE
from typing import List, Tuple, Dict, Any

class FNOLLogic:
    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        if self.api_key:
            self.client = Anthropic(api_key=self.api_key)
        else:
            self.client = None

    def detect_missing_fields(self, extracted_fields: dict) -> List[str]:
        """
        Identify any mandatory fields that are null or empty.
        """
        mandatory = [
            "Policy Number", "Policyholder Name", "Date of Loss",
            "Description", "Asset ID", "Claim Type"
        ]
        return [f for f in mandatory if not extracted_fields.get(f)]

    def calculate_confidence(self, fields: dict, missing: List[str]) -> str:
        """
        Simple confidence score logic.
        """
        all_fields = list(fields.keys())
        found_count = sum(1 for v in fields.values() if v is not None and v != "")
        
        if found_count > 12:
            return "High"
        elif found_count > 6:
            return "Medium"
        else:
            return "Low"

    def determine_route(self, fields: dict, missing: List[str]) -> str:
        """
        Pure Python business rules for routing.
        """
        # --- BLANK TEMPLATE CHECK ---
        if not any(fields.values()):
            return "Form Request"

        desc = str(fields.get("Description") or "").lower()
        claim_type = str(fields.get("Claim Type") or "").lower()
        damage = fields.get("Estimated Damage") or 0.0

        if any(keyword in desc for keyword in ["fraud", "staged", "inconsistent", "suspicious", "scam"]):
            return "Investigation Flag"
        elif "injury" in claim_type or "hospital" in desc or "medical" in desc or "neck pain" in desc:
            return "Specialist Queue"
        elif len(missing) > 0:
            return "Manual Review"
        elif damage < 25000:
            return "Fast-track"
        else:
            return "Manual Review"

    def get_reasoning(self, route: str, fields: dict, missing: List[str]) -> str:
        """
        Generate reasoning explanation.
        """
        if route == "Form Request":
            return "The document was identified as a blank ACORD form template. No claim details were found to process."

        if self.client:
            try:
                field_summary = f"Missing Fields: {', '.join(missing) if missing else 'None'}\n"
                field_summary += f"Claim Type: {fields.get('Claim Type')}\n"
                field_summary += f"Estimated Damage: {fields.get('Estimated Damage')}\n"
                field_summary += f"Description: {fields.get('Description')}"

                message = self.client.messages.create(
                    model="claude-3-haiku-20240307",
                    max_tokens=256,
                    messages=[
                        {"role": "user", "content": REASONING_PROMPT_TEMPLATE.format(route=route, fields=field_summary)}
                    ]
                )
                return message.content[0].text.strip()
            except Exception as e:
                pass
        
        # Fallback Template-based reasoning
        if "Investigation" in route:
            return "The claim was flagged for investigation due to suspicious indicators or fraud-related keywords in the accident description."
        elif "Specialist" in route:
            return "The claim involves personal injury or medical treatment, which requires specialized attention."
        elif "Manual Review" in route:
            if missing:
                return f"Manual review is required because mandatory fields ({', '.join(missing)}) were absent from the document."
            return "This claim requires a manual supervisor review due to high estimated repair costs exceeding the automated threshold."
        elif "Fast-track" in route:
            return "This claim is eligible for fast-track processing as it represents a low-value property damage claim with all mandatory information present."
        return "The claim has been routed for manual review as a standard safety protocol."
