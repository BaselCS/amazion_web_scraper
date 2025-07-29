import firebase_admin
from firebase_admin import db
import json
import time
import logging
from datetime import datetime

from scripper import url_scraper

logger = logging.getLogger(__name__)

# add the file that you donwload from firebase
cred_obj=firebase_admin.credentials.Certificate('connection.json')

#connect the the searivce you want
default_app=firebase_admin.initialize_app(cred_obj,{
    'databaseURL':"https://projectappdb-c6d88-default-rtdb.firebaseio.com/"
    })
REF=db.reference("/")

def update(ref,json):
    try:
        hallper=ref
        hallper.update(json)
        logger.info("Successfully updated data in Firebase")
    except Exception as e:
        logger.error(f"Exception in updating with code {e}")

def read_data(ref):
    try:
        data = ref.get()
        logger.info(f"Successfully read data from Firebase: {len(data) if data else 0} items")
        return data
    except Exception as e:
        logger.error(f"Exception in reading with code {e}")
        return None


def delete_order(userRef, userId):
    """Delete a specific order by userId"""
    try:
        user_order_ref = userRef.child(userId)
        user_order_ref.delete()
        logger.info(f"Successfully deleted order for user {userId}")
        return True
    except Exception as e:
        logger.error(f"Failed to delete order for user {userId}: {e}")
        return False

def process_orders():
    userRef = db.reference("/NewOrder")
    dataRef = db.reference("/Data")
    
    try:
        order = read_data(userRef)
        if not order:
            logger.info("No pending orders found")
            return
        
        logger.info(f"Found {len(order)} pending orders to process")
        
        for userId in order:
            try:
                url = order[userId]
                logger.info(f"Processing order for user {userId}: {url}")
                
                # Scrape the product
                res = url_scraper(url=url, userId=userId, location="sa", retries=3)
                
                if res:
                    logger.info(f"Successfully scraped product for user {userId}")
                    print(f"Scraped data: {res}")
                    
                    # Parse and save to Firebase
                    product_data = json.loads(res)
                    firebase_data = {userId: product_data}
                    update(dataRef, firebase_data)
                    
                    # Delete the completed order
                    if delete_order(userRef, userId):
                        logger.info(f"Successfully completed and deleted order for user {userId}")
                    else:
                        logger.warning(f"Order completed but failed to delete for user {userId}")

                else:
                    logger.error(f"Failed to scrape product for user {userId}")

                # Add a small delay between processing orders
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"Error processing order for user {userId}: {e}")
                continue
                
    except Exception as e:
        logger.error(f"Error in process_orders: {e}")

def run_service():
    """Main service loop that runs 24/7"""
    logger.info("Starting Amazon Scraper Service - Running 24/7")
    logger.info("Service will check for new orders every 3 seconds")
    
    while True:
        try:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            logger.info(f"Checking for new orders at {current_time}")
            
            process_orders()

            time.sleep(3)

        except Exception as e:
            logger.error(f"Unexpected error in service loop: {e}")
            logger.info("Waiting 30 seconds before retry...")
            time.sleep(30)  # Wait longer on errors

if __name__=="__main__":
    try:
        # Start the 24/7 service
        run_service()
    except Exception as e:
        logger.error(f"Fatal error starting service: {e}")
        exit(1)

