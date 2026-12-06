"""
Pydantic Schemas for ResolveIQ AI.
"""
from typing import Optional
from pydantic import BaseModel, Field

class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=4, max_length=128)
    portal_type: str = Field("employee")

class RegisterEmployeeRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=128)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    department_id: Optional[int] = 1

class TicketCreateRequest(BaseModel):
    subject: str = Field(..., min_length=5, max_length=255)
    description: str = Field(..., min_length=10, max_length=8000)
    category_name: Optional[str] = None
    subcategory: Optional[str] = None
    department_name: Optional[str] = "Engineering & Cloud"
    affected_device: str = Field(default="Windows 11 Enterprise Laptop", max_length=128)
    location: str = Field(default="HQ - Tower A, Floor 4", max_length=128)
    impact: str = Field(default="Individual")
    urgency: str = Field(default="Medium")
    priority_override: Optional[str] = None

class TicketUpdateRequest(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    priority_reason: Optional[str] = None
    assigned_agent_id: Optional[int] = None
    resolution_notes: Optional[str] = None
    is_escalated: Optional[bool] = None

class CommentCreateRequest(BaseModel):
    body: str = Field(..., min_length=2, max_length=4000)
    is_internal: bool = False

class FeedbackRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = ""

class RAGQueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=1000)
    category_filter: Optional[str] = None
    top_k: int = Field(default=4, ge=1, le=10)
