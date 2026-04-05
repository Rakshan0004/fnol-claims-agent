SYSTEM_PROMPT = """
You are an expert insurance claims adjuster and data extraction specialist. 
Your task is to extract specific fields from the provided FNOL (First Notice of Loss) document text.
Return the results in a clean, valid JSON format ONLY. 
Use null for any field you cannot find in the text. Do not provide any preamble or analysis, just the JSON.
"""

EXTRACTION_USER_PROMPT_TEMPLATE = """
Please extract the following information from this FNOL text:
- Policy Number
- Policyholder Name
- Effective Dates
- Date of Loss
- Time
- Location
- Description
- Claimant
- Third Parties
- Contact Details
- Asset Type
- Asset ID
- Estimated Damage (as a number, or null if not found)
- Claim Type
- Attachments noted
- Initial Estimate (as a number, or null if not found)

FNOL Text:
---
{text}
---

Return ONLY a JSON object with these exact keys.
"""

REASONING_PROMPT_TEMPLATE = """
A claim has been routed to "{route}" based on the following extracted fields:
{fields}

Explain in 2-3 sentences why this claim was routed to {route}, based on these fields. 
Focus on the logic: mention if it's due to missing data (specify which), high damage value, or the nature of the claim (e.g., injury or fraud indicators).
"""
