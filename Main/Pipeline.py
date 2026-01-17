# imports --------------------------------
from Ai_Evaluation_Interface import call_Evaluation_ai
from Ai_MessageWriter_Interface import call_MessageWriter_ai
#from Json_Functions import PROCESSED_FILE
from SQL_Functions import save_result_db
from SQL_Functions import is_listing_in_db
import hashlib
import time
from Ai_Evaluation_Interface import requirements

# Parameters --------------------------------
def pipeline_start(batch_size: int = 5,db_path="../results.db",dry_run: bool = True): 
    #temp
    listings = [{
    "description": (
        "Spacious 2-bedroom apartment in Berlin Mitte, available from jan 2026, "
        "rent 750€, no pets allowed, close to public transport and shops."
    )
    },{
    "description": (
        "Spacious 2-bedroom apartment in Berlin Mitte, available all time, "
        "rent 400€, pets allowed, close to public transport and shops."
    )
    }]
    
    # call rent api to get description ------------------------
    #listings = fetch_listings(fetch_url)
    for i in range(0, len(listings), batch_size):
            
            batch = listings[i:i+batch_size]
            for item in batch:
                description = item.get("description", "").strip()  # remove leading/trailing spaces

                if not description:
                    # skip this listing if description is empty
                    print("Skipping listing with empty description")
                    continue

                lid = hashlib.md5(description.encode("utf-8")).hexdigest()

                # check if already in DB
                if is_listing_in_db(db_path, lid):
                    print(f"Skipping {lid} — already in DB")
                    continue

                print(f"Processing {lid} ...")

                # call ai to evaluate description against requirements ------------------------
                print(description, "\n")
                evaluation = call_Evaluation_ai(description,"Apartment")
                print(" Eval:", evaluation["fit"], "score", evaluation["score"],"reasons:", evaluation["reasons"])

                record = {
                    "id": lid, "description": description,
                    "fit": evaluation["fit"], "score": evaluation["score"],
                    "reasons": evaluation["reasons"], "message": None
                }

                # 2) if fit -> generate and post
                if evaluation["fit"] and evaluation["score"] >= requirements.get("min_score", 50):
                    # call ai to draft message ------------------------
                    message_text=call_MessageWriter_ai(description,evaluation["reasons"], language=requirements.get("language","English"))
                    print(message_text)
                    record["message"] = message_text
                    # post to rent-service API
                    if(not dry_run):
                        try:
                            #post_message_to_api(send_url, lid, message_text)
                            print(" Sent message for", lid)
                        except Exception as e:
                            print(" Failed to post:", e)

                # save result to DB/log
                save_result_db(db_path, record)
                # small delay to be polite / avoid rate limits
                time.sleep(0.5)
            # after each batch, small pause
            time.sleep(1.0)

pipeline_start()