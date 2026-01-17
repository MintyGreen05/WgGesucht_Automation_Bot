# Main/wg_api_interface.py
import json
from typing import List, Dict, Any
from Main.wgGesuchtClient import WgGesuchtClient


class WgApiInterface:
    def __init__(self, account_file: str = "account.json"):
        self.client = WgGesuchtClient()
        self._load_account(account_file)

    def _load_account(self, account_file: str):
        with open(account_file, "r", encoding="utf-8") as f:
            account = json.load(f)
        self.client.importAccount(account)

    def fetch_offers(
        self,
        city_id: str,
        categories: str,
        max_rent: str,
        min_size: str,
    ) -> List[Dict[str, Any]]:
        """
        Returns offer summaries
        """
        return self.client.offers(city_id, categories, max_rent, min_size)

    def fetch_offer_detail(self, offer_id: str) -> Dict[str, Any]:
        """
        Returns full offer detail including description
        """
        return self.client.offerDetail(offer_id)

    def send_message(self, offer_id: str, message: str):
        """
        Call the plugin's message sending function (if available)
        """
        # Example — adjust ONLY if plugin already supports it
        return self.client.sendMessage(offer_id, message)
