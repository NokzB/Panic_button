class MockBankAdapter:
    """fake bank api for demo"""
    def freeze_account(self, account_id, event_id, payload):
        print(f"Freezing account {account_id} for event {event_id}")
        return {"success": True, "account_id": account_id, "status": "frozen"}