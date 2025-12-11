"""
DASHKA SIGN EASY - Billing Endpoints
Handles plans, subscriptions, and Stripe integration
"""

from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from app.api.v1.auth import CurrentUser
from app.config import settings

router = APIRouter()


# ============ SCHEMAS ============

class PlanFeatures(BaseModel):
    """Schema for plan features."""
    stamps: bool = False
    api_access: bool = False
    priority_support: bool = False
    team_members: int = 0


class Plan(BaseModel):
    """Schema for subscription plan."""
    id: str
    name: str
    display_name: str
    price_eur: float
    docs_per_month: int  # -1 = unlimited
    features: PlanFeatures
    is_popular: bool = False


class PlanListResponse(BaseModel):
    """Schema for plans list response."""
    plans: list[Plan]


class CheckoutRequest(BaseModel):
    """Schema for checkout session request."""
    plan_id: str
    success_url: str = "https://app.dashkasign.eu/billing/success"
    cancel_url: str = "https://app.dashkasign.eu/billing"


class CheckoutResponse(BaseModel):
    """Schema for checkout session response."""
    checkout_url: str
    session_id: str


class PortalResponse(BaseModel):
    """Schema for customer portal response."""
    portal_url: str


class UsageResponse(BaseModel):
    """Schema for usage response."""
    plan: str
    docs_used: int
    docs_limit: int  # -1 = unlimited
    period_start: datetime
    period_end: datetime


class SubscriptionResponse(BaseModel):
    """Schema for subscription response."""
    id: str
    plan: Plan
    status: str
    current_period_start: datetime
    current_period_end: datetime
    cancel_at_period_end: bool


# ============ MOCK DATA ============

PLANS = [
    Plan(
        id="free",
        name="free",
        display_name="Free",
        price_eur=0.0,
        docs_per_month=3,
        features=PlanFeatures(
            stamps=False,
            api_access=False,
            priority_support=False,
        ),
    ),
    Plan(
        id="standard",
        name="standard",
        display_name="Standard",
        price_eur=5.0,
        docs_per_month=-1,  # Unlimited
        features=PlanFeatures(
            stamps=True,
            api_access=False,
            priority_support=False,
        ),
        is_popular=True,
    ),
    Plan(
        id="business",
        name="business",
        display_name="Business",
        price_eur=15.0,
        docs_per_month=-1,  # Unlimited
        features=PlanFeatures(
            stamps=True,
            api_access=True,
            priority_support=True,
            team_members=5,
        ),
    ),
]


# ============ ENDPOINTS ============

@router.get("/plans", response_model=PlanListResponse)
async def list_plans():
    """
    List available subscription plans.
    
    Returns all plans with features and pricing.
    """
    return PlanListResponse(plans=PLANS)


@router.get("/plans/{plan_id}", response_model=Plan)
async def get_plan(plan_id: str):
    """
    Get plan details by ID.
    """
    for plan in PLANS:
        if plan.id == plan_id:
            return plan
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Plan not found",
    )


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout_session(
    current_user: CurrentUser,
    request: CheckoutRequest,
):
    """
    Create Stripe checkout session for subscription.
    
    Returns URL to redirect user to Stripe checkout.
    """
    # Validate plan
    plan = None
    for p in PLANS:
        if p.id == request.plan_id:
            plan = p
            break
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plan not found",
        )
    
    if plan.price_eur == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot create checkout for free plan",
        )
    
    # TODO: Create actual Stripe checkout session
    # import stripe
    # stripe.api_key = settings.STRIPE_SECRET_KEY
    # session = stripe.checkout.Session.create(
    #     customer_email=current_user["email"],
    #     line_items=[{"price": price_id, "quantity": 1}],
    #     mode="subscription",
    #     success_url=request.success_url,
    #     cancel_url=request.cancel_url,
    # )
    
    # Mock response
    return CheckoutResponse(
        checkout_url=f"https://checkout.stripe.com/mock-session-{request.plan_id}",
        session_id=f"cs_mock_{request.plan_id}",
    )


@router.post("/portal", response_model=PortalResponse)
async def create_portal_session(current_user: CurrentUser):
    """
    Create Stripe customer portal session.
    
    Returns URL for user to manage their subscription.
    """
    # TODO: Create actual Stripe portal session
    # import stripe
    # stripe.api_key = settings.STRIPE_SECRET_KEY
    # session = stripe.billing_portal.Session.create(
    #     customer=current_user["stripe_customer_id"],
    #     return_url="https://app.dashkasign.eu/billing",
    # )
    
    return PortalResponse(
        portal_url="https://billing.stripe.com/mock-portal",
    )


@router.get("/subscription", response_model=SubscriptionResponse | None)
async def get_subscription(current_user: CurrentUser):
    """
    Get user's current subscription.
    
    Returns None if user is on free plan.
    """
    # TODO: Fetch from database
    # For now, return mock free plan
    now = datetime.now(timezone.utc)
    
    return SubscriptionResponse(
        id="sub_mock",
        plan=PLANS[0],  # Free plan
        status="active",
        current_period_start=now,
        current_period_end=now,
        cancel_at_period_end=False,
    )


@router.get("/usage", response_model=UsageResponse)
async def get_usage(current_user: CurrentUser):
    """
    Get user's usage for current billing period.
    
    Returns document count and limits.
    """
    # TODO: Fetch from database (usage_tracking table)
    now = datetime.now(timezone.utc)
    
    # Mock: user on free plan with 1 document used
    return UsageResponse(
        plan="free",
        docs_used=1,
        docs_limit=3,
        period_start=now.replace(day=1, hour=0, minute=0, second=0, microsecond=0),
        period_end=now,
    )


@router.post("/webhook")
async def stripe_webhook():
    """
    Stripe webhook endpoint.
    
    Handles subscription events:
    - checkout.session.completed
    - customer.subscription.updated
    - customer.subscription.deleted
    - invoice.paid
    - invoice.payment_failed
    """
    # TODO: Implement webhook handling
    # import stripe
    # payload = await request.body()
    # sig_header = request.headers.get("stripe-signature")
    # event = stripe.Webhook.construct_event(
    #     payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
    # )
    # Handle event types...
    
    return {"received": True}
