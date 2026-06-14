from datetime import datetime

from fastapi import APIRouter, HTTPException, Query

from crud.issues import (
    confirm_issue,
    create_issue,
    delete_issue,
    get_issue,
    list_issues,
    update_issue_analysis,
    update_issue,
)
from schemas.issues import (
    IssueAnalysisResponse,
    IssueConfirmRequest,
    IssueConfirmResponse,
    IssueCreate,
    IssueResponse,
    IssueUpdate,
    MessageResponse,
)
from services.ai_analysis_service import analyze_issue
from services.chat_service import ChatServiceError


router = APIRouter(prefix="/issues", tags=["issues"])

ALLOWED_STATUS = {"open", "analyzing", "resolved", "archived"}


def validate_required_text(value: str, field_name: str):
    if not value.strip():
        raise HTTPException(status_code=400, detail=f"{field_name} cannot be empty")


@router.post("", response_model=IssueResponse)
def create_issue_api(issue: IssueCreate):
    validate_required_text(issue.title, "title")
    validate_required_text(issue.description, "description")

    now = datetime.now().isoformat()
    return create_issue(issue, created_at=now, updated_at=now)


@router.get("", response_model=list[IssueResponse])
def list_issues_api(
    status: str | None = Query(default=None),
    category: str | None = Query(default=None),
):
    return list_issues(status=status, category=category)


@router.get("/{issue_id}", response_model=IssueResponse)
def get_issue_api(issue_id: int):
    issue = get_issue(issue_id)

    if issue is None:
        raise HTTPException(status_code=404, detail="issue not found")

    return issue


@router.patch("/{issue_id}", response_model=IssueResponse)
def update_issue_api(issue_id: int, issue_update: IssueUpdate):
    issue = get_issue(issue_id)

    if issue is None:
        raise HTTPException(status_code=404, detail="issue not found")

    update_data = issue_update.dict(exclude_unset=True)

    for field in ["title", "description", "status"]:
        if update_data.get(field) is None:
            update_data.pop(field, None)

    if "title" in update_data and update_data["title"] is not None:
        validate_required_text(update_data["title"], "title")
        update_data["title"] = update_data["title"].strip()

    if "description" in update_data and update_data["description"] is not None:
        validate_required_text(update_data["description"], "description")
        update_data["description"] = update_data["description"].strip()

    if "status" in update_data and update_data["status"] is not None:
        if update_data["status"] not in ALLOWED_STATUS:
            raise HTTPException(status_code=400, detail="invalid status")

    now = datetime.now().isoformat()
    return update_issue(issue_id, update_data, updated_at=now)


@router.post("/{issue_id}/analyze", response_model=IssueAnalysisResponse)
def analyze_issue_api(issue_id: int):
    issue = get_issue(issue_id)

    if issue is None:
        raise HTTPException(status_code=404, detail="issue not found")

    now = datetime.now().isoformat()
    update_issue(issue_id, {"status": "analyzing"}, updated_at=now)

    try:
        analysis = analyze_issue(issue)
    except ChatServiceError:
        raise HTTPException(status_code=503, detail="Failed to analyze issue")
    except Exception as exc:
        print(f"Issue analysis error: {exc}")
        raise HTTPException(status_code=503, detail="Failed to analyze issue")

    analysis["status"] = "resolved"
    now = datetime.now().isoformat()
    return update_issue_analysis(issue_id, analysis, updated_at=now)


@router.post("/{issue_id}/confirm", response_model=IssueConfirmResponse)
def confirm_issue_api(issue_id: int, request: IssueConfirmRequest):
    issue = get_issue(issue_id)

    if issue is None:
        raise HTTPException(status_code=404, detail="issue not found")

    human_confirmed_result = request.human_confirmed_result.strip()
    if not human_confirmed_result:
        raise HTTPException(
            status_code=400,
            detail="human_confirmed_result cannot be empty",
        )

    now = datetime.now().isoformat()
    return confirm_issue(
        issue_id=issue_id,
        human_confirmed_result=human_confirmed_result,
        updated_at=now,
    )


@router.delete("/{issue_id}", response_model=MessageResponse)
def delete_issue_api(issue_id: int):
    deleted = delete_issue(issue_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="issue not found")

    return {"message": "issue deleted"}
