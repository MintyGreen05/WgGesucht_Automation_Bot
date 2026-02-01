from wgGesuchtClient import WgGesuchtClient
import json
client = WgGesuchtClient()
if client.login('youssefhabashy.work@gmail.com', 'superman123V@!'):
    
    # Logged in, export account
    account = client.exportAccount()

    # Save account object (e.g. Save as file)
    jsonAccount = json.dumps(account)
    with open('../account.json', 'w') as file:
        file.write(jsonAccount)

    # Client is ready, do stuff
client = WgGesuchtClient()