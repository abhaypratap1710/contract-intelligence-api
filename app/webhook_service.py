import asyncio
import httpx
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from app.models import WebhookEvent

logger = logging.getLogger(__name__)


class WebhookService:
    """Service for sending webhook notifications."""
    
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self._queue: asyncio.Queue = asyncio.Queue()
        self._worker_task: Optional[asyncio.Task] = None
    
    async def start(self):
        """Start the webhook worker."""
        if self._worker_task is None:
            self._worker_task = asyncio.create_task(self._worker())
            logger.info("Webhook service started")
    
    async def stop(self):
        """Stop the webhook worker."""
        if self._worker_task:
            self._worker_task.cancel()
            try:
                await self._worker_task
            except asyncio.CancelledError:
                pass
            self._worker_task = None
            logger.info("Webhook service stopped")
    
    async def send_event(self, webhook_url: str, event_type: str, 
                        document_id: str, data: Dict[str, Any]):
        """
        Queue a webhook event to be sent.
        
        Args:
            webhook_url: Target URL for webhook
            event_type: Type of event (e.g., "extraction_complete")
            document_id: Document ID
            data: Event payload data
        """
        event = WebhookEvent(
            event_type=event_type,
            document_id=document_id,
            timestamp=datetime.utcnow(),
            data=data
        )
        
        await self._queue.put((webhook_url, event))
        logger.info(f"Queued webhook event: {event_type} for doc {document_id}")
    
    async def _worker(self):
        """Background worker that processes webhook queue."""
        while True:
            try:
                webhook_url, event = await self._queue.get()
                await self._send_webhook(webhook_url, event)
                self._queue.task_done()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in webhook worker: {e}")
    
    async def _send_webhook(self, webhook_url: str, event: WebhookEvent):
        """
        Send webhook HTTP POST request.
        
        Args:
            webhook_url: Target URL
            event: Event to send
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    webhook_url,
                    json=event.model_dump(mode='json'),
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code >= 200 and response.status_code < 300:
                    logger.info(f"Webhook sent successfully to {webhook_url}: {event.event_type}")
                else:
                    logger.warning(f"Webhook returned status {response.status_code}: {webhook_url}")
                    
        except httpx.TimeoutException:
            logger.error(f"Webhook timeout: {webhook_url}")
        except Exception as e:
            logger.error(f"Failed to send webhook to {webhook_url}: {e}")


# Global webhook service instance
webhook_service = WebhookService()
