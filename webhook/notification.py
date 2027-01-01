import requests

PARTNER_URL = "https://partner.example.com/webhook"

def send_order_notification(order_data):
    """
    Sends order data to the external partner webhook.
    Returns the JSON response on success, or None if a timeout occurs.
    """
    try:
        response = requests.post(PARTNER_URL, json=order_data, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        # Timeout while notifying partner; treat as non-fatal
        return None
