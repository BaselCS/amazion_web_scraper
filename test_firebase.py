#!/usr/bin/env python3

import firebase_admin
from firebase_admin import db
import json

# Initialize Firebase (reuse existing connection)
try:
    # Try to get existing app
    app = firebase_admin.get_app()
except ValueError:
    # Initialize if not already done
    cred_obj = firebase_admin.credentials.Certificate('connection.json')
    app = firebase_admin.initialize_app(cred_obj, {
        'databaseURL': "https://projectappdb-c6d88-default-rtdb.firebaseio.com/"
    })

def test_firebase_data():
    """Test function to check what data is stored in Firebase"""
    
    print("🔍 Testing Firebase Data Storage")
    print("=" * 40)
    
    # Get references
    newOrderRef = db.reference("/NewOrder")
    dataRef = db.reference("/Data")
    
    print("📥 NewOrder data (URLs to scrape):")
    print("-" * 35)
    newOrder_data = newOrderRef.get()
    if newOrder_data:
        for userId, url in newOrder_data.items():
            print(f"User {userId}: {url}")
    else:
        print("No data found in NewOrder")
    
    print("\n📦 Data (Scraped products):")
    print("-" * 30)
    scraped_data = dataRef.get()
    if scraped_data:
        for userId, productData in scraped_data.items():
            print(f"\n👤 User: {userId}")
            print(f"🏷️  Product: {productData.get('name', 'N/A')}")
            print(f"📝 Title: {productData.get('title', 'N/A')[:60]}...")
            print(f"💰 Price: {productData.get('pricing_unit', '')} {productData.get('price', 'N/A')}")
            print(f"⭐ Rating: {productData.get('rating', 'N/A')}")
            print(f"🖼️  Image: {productData.get('imageUrl', 'N/A')}")
    else:
        print("No scraped data found")

if __name__ == "__main__":
    test_firebase_data()
