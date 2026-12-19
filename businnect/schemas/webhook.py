from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class WebhookEndpoint(BaseModel):
    id: str
    name: str
    url: str
    event_types: List[str]
    is_active: bool
    # Only in the answers of create and rotate_secret.
    secret: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class WebhookDelivery(BaseModel):
    id: str
    endpoint_id: Optional[str] = None
    event_id: Optional[str] = None
    event_type: Optional[str] = None
    # The JSON body that was sent.
    payload: Dict[str, Any]
    response_status_code: Optional[int] = None
    response_body: Optional[str] = None
    attempt_count: int = 1
    dispatched_at: Optional[str] = None
    succeeded_at: Optional[str] = None
    failed_at: Optional[str] = None
    last_error: Optional[str] = None
