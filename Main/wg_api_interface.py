# Main/wg_api_interface.py
import json
from typing import List, Dict, Any
from pathlib import Path
from wgGesuchtClient import WgGesuchtClient
import time

class WgApiInterface:
    def __init__(self):
        self.client = WgGesuchtClient()
        self._load_account()

    def _load_account(self):
        with open('../account.json', 'r') as file:
            jsonAccount = file.read()
            account = json.loads(jsonAccount)
            self.client.importAccount(account)

   


    def fetch_offers(self):
        
        # Load search parameters
        with open("../search_data.json", "r") as file:
            search_details = json.load(file)

        # Fields we want to keep
        desired_fields = {
            "offer_id",
            "city_name",
            "geo_latitude",
            "geo_longitude",
            "total_costs",
            "bond_costs",
            "available_from_date",
            "offer_title",
            "freetext_property_description",
            "freetext_area_description",
            "freetext_flatshare",
            "freetext_other",
            "social_meta_text",
            "searching_for_age_from",
            "searching_for_age_to"
        }

        # Helper function for retry with exponential backoff
        def safe_api_call(func, *args, retries=3, initial_delay=1, **kwargs):
            delay = initial_delay
            for attempt in range(retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"API call failed (attempt {attempt + 1}): {e}")
                    time.sleep(delay)
                    delay *= 3  # exponential backoff
            return None

        all_offer_details = []
        page = 1

        REQ_FILE = Path("../options.json")
        options = json.loads(REQ_FILE.read_text(encoding="utf-8"))
        while page <= options[1].get("number_of_pages", 20):
            print(page, "out of", options[1].get("number_of_pages", 20), "Pages being fetched...")
            # Fetch minimal offers for this page
            try:
                offers = safe_api_call(
                    self.client.offers,
                    search_details["city_id"],
                    search_details["catagories"],
                    search_details["max_rent"],
                    search_details["min_size"],
                    str(page)
                )
            except KeyError as e:
                print(f"Missing search parameter: {e}")
                break

            if not offers:
                break  # no more offers or failed after retries

            # Fetch full details for each offer
            for offer in offers:
                offer_id = offer.get("offer_id")
                if not offer_id:
                    continue  # skip invalid offers

                full_details = safe_api_call(self.client.offerDetail, offer_id)
                if full_details:
                    # Keep only the filtered fields
                    filtered_offer = {k: full_details.get(k) for k in desired_fields}
                    all_offer_details.append(filtered_offer)

                # Small delay between calls to avoid hitting API too fast
                time.sleep(0.2)

            page += 1
            # Optional: small delay between pages
            time.sleep(0.3)

        return all_offer_details

    def send_message(self, offer_id: str, message: str):
        """
        Call the plugin's message sending function (if available)
        """
        # Example — adjust ONLY if plugin already supports it
        return self.client.contactOffer(offer_id, message)
