from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any

class ExtractedFields(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    policy_number: Optional[str] = Field(None, alias="Policy Number")
    policyholder_name: Optional[str] = Field(None, alias="Policyholder Name")
    effective_dates: Optional[str] = Field(None, alias="Effective Dates")
    date_of_loss: Optional[str] = Field(None, alias="Date of Loss")
    time: Optional[str] = Field(None, alias="Time")
    location: Optional[str] = Field(None, alias="Location")
    description: Optional[str] = Field(None, alias="Description")
    claimant: Optional[str] = Field(None, alias="Claimant")
    third_parties: Optional[str] = Field(None, alias="Third Parties")
    contact_details: Optional[str] = Field(None, alias="Contact Details")
    asset_type: Optional[str] = Field(None, alias="Asset Type")
    asset_id: Optional[str] = Field(None, alias="Asset ID")
    estimated_damage: Optional[float] = Field(None, alias="Estimated Damage")
    claim_type: Optional[str] = Field(None, alias="Claim Type")
    attachments_noted: Optional[str] = Field(None, alias="Attachments noted")
    initial_estimate: Optional[float] = Field(None, alias="Initial Estimate")

class ProcessingResult(BaseModel):
    extractedFields: Dict[str, Any]
    missingFields: List[str]
    recommendedRoute: str
    confidence: str
    reasoning: str
