"""
FastAPI Routes for Email Assistant
Provides REST API endpoints for all email assistant functionality.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from dotenv import load_dotenv
import os

from ai_backend import AIBackend
from email_handler import EmailHandler
from email_categorizer import EmailCategorizer, EmailCategory, DateCategory

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="AI Email Assistant API",
    description="REST API for intelligent email management with AI-powered categorization and analysis",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this based on your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances (initialized on startup)
email_handler: Optional[EmailHandler] = None
ai_backend: Optional[AIBackend] = None
categorizer: Optional[EmailCategorizer] = None
current_emails: List[Dict] = []
organized_emails: Dict = {}


# ============================================================================
# Pydantic Models for Request/Response Validation
# ============================================================================

class EmailSummary(BaseModel):
    """Email summary response model."""
    id: str
    subject: str
    from_: str = Field(..., alias="from")
    date: str
    body: str
    has_attachments: bool = False
    attachment_count: int = 0
    category: Optional[str] = None
    date_category: Optional[str] = None
    
    class Config:
        populate_by_name = True


class EmailDetail(BaseModel):
    """Detailed email response model."""
    id: str
    subject: str
    from_: str = Field(..., alias="from")
    date: str
    body: str
    has_attachments: bool = False
    attachment_count: int = 0
    category: Optional[str] = None
    date_category: Optional[str] = None
    
    class Config:
        populate_by_name = True


class FetchEmailsRequest(BaseModel):
    """Request model for fetching emails."""
    criteria: str = Field(default="UNSEEN", description="IMAP search criteria (e.g., 'UNSEEN', 'ALL', 'SINCE_TODAY')")
    limit: int = Field(default=20, ge=1, le=100, description="Maximum number of emails to fetch")
    folder: str = Field(default="INBOX", description="Email folder to search")


class FetchEmailsResponse(BaseModel):
    """Response model for fetching emails."""
    success: bool
    count: int
    emails: List[EmailSummary]
    message: Optional[str] = None


class CategorizeRequest(BaseModel):
    """Request model for email categorization."""
    limit: int = Field(default=50, ge=1, le=200, description="Maximum number of emails to categorize")


class CategorySummary(BaseModel):
    """Summary of emails in a category."""
    category: str
    icon: str
    description: str
    count: int
    date_breakdown: Dict[str, int]


class CategorizeResponse(BaseModel):
    """Response model for categorization."""
    success: bool
    total_emails: int
    categories: List[CategorySummary]
    message: Optional[str] = None


class CategoryEmailsRequest(BaseModel):
    """Request model for viewing category emails."""
    category: str = Field(..., description="Category name (primary/social/promotions/notifications)")
    date_filter: Optional[str] = Field(None, description="Date filter (today/yesterday/this_week/this_month/older)")


class SummarizeRequest(BaseModel):
    """Request model for email summarization."""
    email_id: Optional[str] = Field(None, description="Specific email ID to summarize")
    summarize_all: bool = Field(default=False, description="Summarize all current emails")


class SummarizeResponse(BaseModel):
    """Response model for summarization."""
    success: bool
    summary: str
    email_id: Optional[str] = None


class DraftReplyRequest(BaseModel):
    """Request model for drafting replies."""
    email_id: str = Field(..., description="Email ID to reply to")
    context: Optional[str] = Field(None, description="Additional context or instructions")


class DraftReplyResponse(BaseModel):
    """Response model for draft replies."""
    success: bool
    draft: str
    original_email_id: str


class SearchRequest(BaseModel):
    """Request model for email search."""
    query: str = Field(..., description="Search query")
    in_category: Optional[str] = Field(None, description="Search within specific category")


class SearchResponse(BaseModel):
    """Response model for search results."""
    success: bool
    results: List[EmailSummary]
    count: int
    query: str


class AIQueryRequest(BaseModel):
    """Request model for general AI queries."""
    query: str = Field(..., description="User query about emails")


class AIQueryResponse(BaseModel):
    """Response model for AI queries."""
    success: bool
    response: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    email_connected: bool
    ai_provider: str
    timestamp: datetime


class ErrorResponse(BaseModel):
    """Error response model."""
    success: bool = False
    error: str
    detail: Optional[str] = None


# ============================================================================
# Startup and Shutdown Events
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize connections on startup."""
    global email_handler, ai_backend, categorizer
    
    try:
        # Initialize AI backend
        ai_backend = AIBackend()
        print(f"✓ AI backend initialized: {ai_backend.provider}")
        
        # Initialize email handler
        email_handler = EmailHandler()
        print(f"✓ Email connection established")
        
        # Initialize categorizer
        categorizer = EmailCategorizer(ai_backend)
        print(f"✓ Email categorizer initialized")
        
    except Exception as e:
        print(f"✗ Startup error: {str(e)}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    global email_handler
    if email_handler:
        email_handler.close()
        print("✓ Email connection closed")


# ============================================================================
# API Routes
# ============================================================================

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API information."""
    return {
        "name": "AI Email Assistant API",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    Returns the status of all services.
    """
    return HealthResponse(
        status="healthy",
        email_connected=email_handler is not None and email_handler.connection is not None,
        ai_provider=ai_backend.provider if ai_backend else "unknown",
        timestamp=datetime.now()
    )


# ============================================================================
# Email Fetching Endpoints
# ============================================================================

@app.post("/emails/fetch", response_model=FetchEmailsResponse, tags=["Emails"])
async def fetch_emails(request: FetchEmailsRequest):
    """
    Fetch emails from the server.
    
    - **criteria**: IMAP search criteria (UNSEEN, ALL, SINCE_TODAY)
    - **limit**: Maximum number of emails (1-100)
    - **folder**: Email folder to search (default: INBOX)
    """
    try:
        global current_emails
        
        emails = email_handler.fetch_emails(
            criteria=request.criteria,
            limit=request.limit,
            folder=request.folder
        )
        
        current_emails = emails
        
        # Convert to response format
        email_summaries = []
        for email in emails:
            # Get full body and add attachment note if needed
            body = email.get('body', '')
            has_attachments = email.get('has_attachments', False)
            attachment_count = email.get('attachment_count', 0)
            
            if has_attachments:
                attachment_note = f"\n\n[This email contains {attachment_count} attached file{'s' if attachment_count > 1 else ''}]"
                body = body + attachment_note
            
            email_summaries.append(EmailSummary(
                id=email['id'],
                **{"from": email['from']},
                subject=email['subject'],
                date=email['date'],
                body=body,
                has_attachments=has_attachments,
                attachment_count=attachment_count,
                category=email.get('category'),
                date_category=email.get('date_category')
            ))
        
        return FetchEmailsResponse(
            success=True,
            count=len(emails),
            emails=email_summaries,
            message=f"Successfully fetched {len(emails)} emails"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching emails: {str(e)}"
        )


@app.get("/emails/{email_id}", response_model=EmailDetail, tags=["Emails"])
async def get_email_detail(email_id: str):
    """
    Get detailed information about a specific email.
    
    - **email_id**: The email ID to retrieve
    """
    try:
        # Find email in current_emails
        email = next((e for e in current_emails if e['id'] == email_id), None)
        
        if not email:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Email not found"
            )
        
        # Get body and add attachment note if needed
        body = email.get('body', '')
        has_attachments = email.get('has_attachments', False)
        attachment_count = email.get('attachment_count', 0)
        
        if has_attachments:
            attachment_note = f"\n\n[This email contains {attachment_count} attached file{'s' if attachment_count > 1 else ''}]"
            body = body + attachment_note
        
        return EmailDetail(
            id=email['id'],
            **{"from": email['from']},
            subject=email['subject'],
            date=email['date'],
            body=body,
            has_attachments=has_attachments,
            attachment_count=attachment_count,
            category=email.get('category'),
            date_category=email.get('date_category')
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving email: {str(e)}"
        )


@app.get("/emails/folders/list", response_model=List[str], tags=["Emails"])
async def list_folders():
    """Get list of available email folders."""
    try:
        folders = email_handler.get_folders()
        return folders
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error listing folders: {str(e)}"
        )


# ============================================================================
# Email Actions Endpoints
# ============================================================================

@app.post("/emails/{email_id}/mark-read", tags=["Email Actions"])
async def mark_email_as_read(email_id: str):
    """Mark an email as read."""
    try:
        email_handler.mark_as_read(email_id)
        return {"success": True, "message": "Email marked as read"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error marking email as read: {str(e)}"
        )


@app.post("/emails/{email_id}/mark-unread", tags=["Email Actions"])
async def mark_email_as_unread(email_id: str):
    """Mark an email as unread."""
    try:
        email_handler.mark_as_unread(email_id)
        return {"success": True, "message": "Email marked as unread"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error marking email as unread: {str(e)}"
        )


# ============================================================================
# Categorization Endpoints
# ============================================================================

@app.post("/emails/categorize", response_model=CategorizeResponse, tags=["Categories"])
async def categorize_emails(request: CategorizeRequest, background_tasks: BackgroundTasks):
    """
    Categorize emails using AI.
    
    This endpoint analyzes emails and organizes them into:
    - Primary (important work/personal emails)
    - Social (social media notifications)
    - Promotions (marketing emails)
    - Notifications (system notifications)
    
    Each email is also categorized by date (today, yesterday, this week, etc.)
    """
    try:
        global current_emails, organized_emails
        
        # Fetch emails if not already loaded
        if not current_emails:
            current_emails = email_handler.fetch_emails(
                criteria="ALL",
                limit=request.limit
            )
        
        # Categorize emails
        categorized = categorizer.batch_categorize(current_emails, show_progress=False)
        
        # Cache categories
        for email in categorized:
            email_handler.cache_email_category(
                email['id'],
                email['category'],
                email['date_category']
            )
        
        # Organize by category and date
        organized_emails = categorizer.organize_emails(categorized)
        
        # Build response
        category_summaries = []
        for category in EmailCategory.ALL_CATEGORIES:
            category_emails = organized_emails.get(category, {})
            
            # Count by date
            date_breakdown = {}
            total_count = 0
            for date_cat in DateCategory.ALL_DATE_CATEGORIES:
                count = len(category_emails.get(date_cat, []))
                date_breakdown[date_cat] = count
                total_count += count
            
            category_summaries.append(CategorySummary(
                category=category,
                icon=EmailCategory.CATEGORY_ICONS[category],
                description=EmailCategory.CATEGORY_DESCRIPTIONS[category],
                count=total_count,
                date_breakdown=date_breakdown
            ))
        
        return CategorizeResponse(
            success=True,
            total_emails=len(categorized),
            categories=category_summaries,
            message=f"Successfully categorized {len(categorized)} emails"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error categorizing emails: {str(e)}"
        )


@app.get("/categories", response_model=List[CategorySummary], tags=["Categories"])
async def get_categories_overview():
    """
    Get overview of all email categories.
    
    Returns count and breakdown for each category.
    """
    try:
        if not organized_emails:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No categorized emails. Please run /emails/categorize first."
            )
        
        category_summaries = []
        for category in EmailCategory.ALL_CATEGORIES:
            category_emails = organized_emails.get(category, {})
            
            date_breakdown = {}
            total_count = 0
            for date_cat in DateCategory.ALL_DATE_CATEGORIES:
                count = len(category_emails.get(date_cat, []))
                date_breakdown[date_cat] = count
                total_count += count
            
            category_summaries.append(CategorySummary(
                category=category,
                icon=EmailCategory.CATEGORY_ICONS[category],
                description=EmailCategory.CATEGORY_DESCRIPTIONS[category],
                count=total_count,
                date_breakdown=date_breakdown
            ))
        
        return category_summaries
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving categories: {str(e)}"
        )


@app.post("/categories/{category}/emails", response_model=FetchEmailsResponse, tags=["Categories"])
async def get_category_emails(category: str, request: CategoryEmailsRequest):
    """
    Get emails from a specific category.
    
    - **category**: Category name (primary/social/promotions/notifications)
    - **date_filter**: Optional date filter (today/yesterday/this_week/this_month/older)
    """
    try:
        if not organized_emails:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No categorized emails. Please run /emails/categorize first."
            )
        
        if category not in EmailCategory.ALL_CATEGORIES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid category. Must be one of: {', '.join(EmailCategory.ALL_CATEGORIES)}"
            )
        
        category_emails = organized_emails.get(category, {})
        
        # Filter by date if specified
        if request.date_filter:
            if request.date_filter not in DateCategory.ALL_DATE_CATEGORIES:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid date filter. Must be one of: {', '.join(DateCategory.ALL_DATE_CATEGORIES)}"
                )
            emails = category_emails.get(request.date_filter, [])
        else:
            # Get all emails from category
            emails = []
            for date_cat in DateCategory.ALL_DATE_CATEGORIES:
                emails.extend(category_emails.get(date_cat, []))
        
        # Convert to response format
        email_summaries = []
        for email in emails:
            # Get full body and add attachment note if needed
            body = email.get('body', '')
            has_attachments = email.get('has_attachments', False)
            attachment_count = email.get('attachment_count', 0)
            
            if has_attachments:
                attachment_note = f"\n\n[This email contains {attachment_count} attached file{'s' if attachment_count > 1 else ''}]"
                body = body + attachment_note
            
            email_summaries.append(EmailSummary(
                id=email['id'],
                **{"from": email['from']},
                subject=email['subject'],
                date=email['date'],
                body=body,
                has_attachments=has_attachments,
                attachment_count=attachment_count,
                category=email.get('category'),
                date_category=email.get('date_category')
            ))
        
        return FetchEmailsResponse(
            success=True,
            count=len(emails),
            emails=email_summaries,
            message=f"Found {len(emails)} emails in {category}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving category emails: {str(e)}"
        )


# ============================================================================
# AI-Powered Features Endpoints
# ============================================================================

@app.post("/ai/summarize", response_model=SummarizeResponse, tags=["AI Features"])
async def summarize_email(request: SummarizeRequest):
    """
    Summarize email(s) using AI.
    
    - **email_id**: Specific email to summarize (optional)
    - **summarize_all**: If true, summarize all current emails
    """
    try:
        if request.email_id:
            # Summarize specific email
            email = next((e for e in current_emails if e['id'] == request.email_id), None)
            if not email:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Email not found"
                )
            
            prompt = f"Summarize this email concisely:\n\nFrom: {email['from']}\nSubject: {email['subject']}\n\n{email['body']}"
            summary = ai_backend.generate_response(prompt)
            
            return SummarizeResponse(
                success=True,
                summary=summary,
                email_id=request.email_id
            )
        
        elif request.summarize_all:
            # Summarize all emails
            if not current_emails:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No emails loaded. Please fetch emails first."
                )
            
            email_contents = [
                f"From: {e['from']}\nSubject: {e['subject']}\nPreview: {e['body'][:200]}"
                for e in current_emails[:10]  # Limit to 10 for API efficiency
            ]
            
            prompt = f"Summarize these emails, highlighting important ones:\n\n" + "\n\n---\n\n".join(email_contents)
            summary = ai_backend.generate_response(prompt, max_tokens=800)
            
            return SummarizeResponse(
                success=True,
                summary=summary
            )
        
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Must provide email_id or set summarize_all to true"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error summarizing: {str(e)}"
        )


@app.post("/ai/draft-reply", response_model=DraftReplyResponse, tags=["AI Features"])
async def draft_reply(request: DraftReplyRequest):
    """
    Draft a reply to an email using AI.
    
    - **email_id**: Email to reply to
    - **context**: Additional context or instructions (optional)
    """
    try:
        # Find the email
        email = next((e for e in current_emails if e['id'] == request.email_id), None)
        if not email:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Email not found"
            )
        
        # Build prompt
        prompt = f"""Draft a professional reply to this email:

From: {email['from']}
Subject: {email['subject']}

{email['body']}

{f"Additional instructions: {request.context}" if request.context else "Please write a clear, professional response."}"""
        
        draft = ai_backend.generate_response(prompt, max_tokens=600)
        
        return DraftReplyResponse(
            success=True,
            draft=draft,
            original_email_id=request.email_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error drafting reply: {str(e)}"
        )


@app.post("/ai/query", response_model=AIQueryResponse, tags=["AI Features"])
async def ai_query(request: AIQueryRequest):
    """
    Ask AI a question about your emails.
    
    - **query**: Your question or request
    """
    try:
        # Provide email context
        email_context = "\n\n".join([
            f"Email #{i+1}:\nFrom: {e['from']}\nSubject: {e['subject']}\nBody: {e['body'][:300]}..."
            for i, e in enumerate(current_emails[:5])
        ])
        
        prompt = f"""User query: {request.query}

Recent emails context:
{email_context}

Please help the user with their request."""
        
        response = ai_backend.generate_response(prompt, max_tokens=800)
        
        return AIQueryResponse(
            success=True,
            response=response
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing query: {str(e)}"
        )


@app.post("/ai/search", response_model=SearchResponse, tags=["AI Features"])
async def search_emails(request: SearchRequest):
    """
    Search emails using natural language.
    
    - **query**: Search query
    - **in_category**: Optional category to search within
    """
    try:
        # Determine which emails to search
        if request.in_category:
            if request.in_category not in EmailCategory.ALL_CATEGORIES:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid category"
                )
            
            if not organized_emails:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Please categorize emails first"
                )
            
            # Get emails from specific category
            category_emails = organized_emails.get(request.in_category, {})
            search_emails_list = []
            for date_cat in DateCategory.ALL_DATE_CATEGORIES:
                search_emails_list.extend(category_emails.get(date_cat, []))
        else:
            search_emails_list = current_emails
        
        if not search_emails_list:
            return SearchResponse(
                success=True,
                results=[],
                count=0,
                query=request.query
            )
        
        # Use AI to find relevant emails
        email_summaries_text = [
            f"#{i+1} From: {e['from']} | Subject: {e['subject']}"
            for i, e in enumerate(search_emails_list)
        ]
        
        prompt = f"""User wants to search emails. Query: "{request.query}"

Available emails:
{chr(10).join(email_summaries_text[:50])}

List the email numbers that match their search query. Return only the numbers separated by commas."""
        
        ai_response = ai_backend.generate_response(prompt, max_tokens=200)
        
        # Parse AI response for email numbers
        import re
        numbers = re.findall(r'\d+', ai_response)
        matching_emails = []
        
        for num_str in numbers:
            try:
                idx = int(num_str) - 1
                if 0 <= idx < len(search_emails_list):
                    matching_emails.append(search_emails_list[idx])
            except:
                continue
        
        # Convert to response format
        results = []
        for email in matching_emails:
            # Get full body and add attachment note if needed
            body = email.get('body', '')
            has_attachments = email.get('has_attachments', False)
            attachment_count = email.get('attachment_count', 0)
            
            if has_attachments:
                attachment_note = f"\n\n[This email contains {attachment_count} attached file{'s' if attachment_count > 1 else ''}]"
                body = body + attachment_note
            
            results.append(EmailSummary(
                id=email['id'],
                **{"from": email['from']},
                subject=email['subject'],
                date=email['date'],
                body=body,
                has_attachments=has_attachments,
                attachment_count=attachment_count,
                category=email.get('category'),
                date_category=email.get('date_category')
            ))
        
        return SearchResponse(
            success=True,
            results=results,
            count=len(results),
            query=request.query
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching emails: {str(e)}"
        )


# ============================================================================
# Settings and Configuration Endpoints
# ============================================================================

@app.get("/settings", tags=["Settings"])
async def get_settings():
    """Get current application settings."""
    return {
        "email_address": email_handler.email_address if email_handler else None,
        "imap_server": email_handler.imap_server if email_handler else None,
        "ai_provider": ai_backend.provider if ai_backend else None,
        "ai_model": ai_backend.model if ai_backend else None,
        "categories": EmailCategory.ALL_CATEGORIES,
        "date_categories": DateCategory.ALL_DATE_CATEGORIES
    }


# ============================================================================
# Error Handlers
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return {
        "success": False,
        "error": exc.detail,
        "status_code": exc.status_code
    }


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    return {
        "success": False,
        "error": "Internal server error",
        "detail": str(exc)
    }


# ============================================================================
# Run the application
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("API_PORT", "8000"))
    host = os.getenv("API_HOST", "127.0.0.1")
    
    print(f"\n{'='*60}")
    print(f"🚀 Starting AI Email Assistant API")
    print(f"{'='*60}")
    print(f"📡 Host: {host}")
    print(f"🔌 Port: {port}")
    print(f"📖 Docs: http://{host}:{port}/docs")
    print(f"{'='*60}\n")
    
    uvicorn.run(
        "api_routes:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )

