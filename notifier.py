import requests
from models import db, NotificationLog
from datetime import datetime


class AuthorityNotifier:
    """sends panic aerts to authorities (mock)"""
    
    def __init__(self, webhook_url="https//httpbin.org/post"):
        # for demo purposes. will be replaced ith real endpoint upon deployment
        self.webhook_url = webhook_url
        
    def alert(self, event):
        payload = {
            "event_id": str(event.id),
            "user_id": str(event.user_id),
            "account_id": event.account_id,
            "latitude": event.latitude,
            "longitude": event.longitude,
            "status": event.status
        }

        log = NotificationLog(
            event_id=event.id,
            account_id=event.account_id,
            notified_at=datetime.now()
        )
        db.session.add(log)
        db.session.commit()
        print(f"[AUTHORITY] Notifying authorities at {self.webhook_url} with payload: {payload}")
            
        try:
            r = requests.post(self.webhook_url, json=payload, timeout=10)
            r.raise_for_status()
            return {"sent": True, "response": r.json()}
        except Exception as e:
            print(f"[AUTHORITY] Failed to notify: {e}")
            return {"sent": False, "error": str(e)}
        