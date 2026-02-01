# imports --------------------------------
from Ai_Evaluation_Interface import call_Evaluation_ai
from Ai_MessageWriter_Interface import call_MessageWriter_ai
#from Json_Functions import PROCESSED_FILE
from SQL_Functions import save_result_db
from SQL_Functions import is_listing_in_db
from SQL_Functions import get_listing_message
from wg_api_interface import WgApiInterface
from wgGesuchtClient import WgGesuchtClient

import json
import hashlib
import time
from Ai_Evaluation_Interface import options

wg_api = WgApiInterface()

# Parameters --------------------------------
def pipeline_start(batch_size: int = 5,db_path="../results.db",dry_run: bool = True,update_run: bool = False): 
    #temp
    print("fetching listings from wg-gesucht...")
    listings = wg_api.fetch_offers()
    print("fetched ", len(listings), " listings from wg-gesucht")
    
    # call rent api to get description ------------------------
    #listings = fetch_listings(fetch_url)
    for i in range(0, len(listings), batch_size):
            batch_number = i // batch_size + 1
            batch = listings[i:i+batch_size]
            item_number = 1
            for item in batch:
                print("---------------------------------------------------")
                print(item_number,"/", 5, " item in batch ", batch_number ,"  ", item_number+ i, "/", len(listings))
                #description = item.get("description", "").strip()  # remove leading/trailing spaces

                """if not description:
                    # skip this listing if description is empty
                    print("Skipping listing with empty description")
                    continue"""

                lid = item.get("offer_id", "")

                if not lid:
                    # skip this listing if id is empty
                    print("Skipping listing with empty id")
                    item_number += 1
                    continue

                # check if already in DB
                if not update_run:
                    if is_listing_in_db(db_path, lid):
                        print(f"Skipping {lid} — already in DB")
                        item_number += 1
                        continue
                else:
                    if is_listing_in_db(db_path, lid) and get_listing_message(db_path, lid):
                        print(f"Skipping {lid} — already messaged in DB")
                        item_number += 1
                        continue

                print(f"Evaluating {lid} ...")

                # call ai to evaluate description against requirements ------------------------
                #print(item, "\n")
                evaluation = call_Evaluation_ai(item,"Apartment")
                print(" Eval:", evaluation["fit"], "score", evaluation["score"],"reasons:", evaluation["reasons"])

                record = {
                    "id": lid, "item": str(item),
                    "fit": evaluation["fit"], "score": evaluation["score"],
                    "reasons": evaluation["reasons"], "message": None, "message_sent": 0
                }

                # 2) if fit -> generate and post
                if evaluation["fit"] and evaluation["score"] >= options[1].get("min_score", 50):
                    # call ai to draft message ------------------------
                    print(f"Generating Message {lid} ...")
                    message_text=call_MessageWriter_ai(item,evaluation["reasons"], language=options[1].get("language","English"))
                    print("message to be sent:" + message_text)
                    record["message"] = message_text
                    # post to rent-service API
                    if(not dry_run):
                        """try:"""
                            #post_message_to_api(send_url, lid, message_text)
                        wg_api.send_message(lid, message_text)
                        record["message_sent"] = 1
                        print("Sent message for", lid)

                        """except Exception as e:
                            print(" Failed to post:", e)"""

                # save result to DB/log
                save_result_db(db_path, record)
                # small delay to be polite / avoid rate limits
                item_number += 1
                time.sleep(0.5)
            # after each batch, small pause
            time.sleep(1.0)

while(True):
    pipeline_start(dry_run= True, update_run= True)
    time.sleep(5 * 60 * 60*2)  # wait 5 minutes before next run
