"""ES: Rutas públicas mínimas para callbacks firmados.

EN: Minimal public routes for signed callbacks.
"""

from django.urls import path

from apps.notifications.webhooks import delivery_status_webhook, meta_whatsapp_webhook

app_name = "notification_webhooks"

urlpatterns = [
    path("delivery-status/", delivery_status_webhook, name="delivery_status"),
    path("whatsapp/", meta_whatsapp_webhook, name="whatsapp"),
]
