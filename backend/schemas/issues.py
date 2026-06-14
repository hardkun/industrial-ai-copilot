from pydantic import BaseModel


class IssueCreate(BaseModel):
    title: str
    description: str
    category: str | None = None


class IssueUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    category: str | None = None
    status: str | None = None


class IssueResponse(BaseModel):
    id: int
    title: str
    description: str
    category: str | None = None
    status: str
    ai_summary: str | None = None
    ai_possible_causes: str | None = None
    ai_suggestions: str | None = None
    risk_notice: str | None = None
    human_confirmed_result: str | None = None
    created_at: str
    updated_at: str


class IssueAnalysisResponse(IssueResponse):
    pass


class IssueConfirmRequest(BaseModel):
    human_confirmed_result: str


class IssueConfirmResponse(IssueResponse):
    pass


class MessageResponse(BaseModel):
    message: str
