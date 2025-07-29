#!/usr/bin/env python3

import firebase_admin
from firebase_admin import db
import json

# Initialize Firebase (reuse existing connection if available)
try:
    app = firebase_admin.get_app()
except ValueError:
    cred_obj = firebase_admin.credentials.Certificate('connection.json')
    app = firebase_admin.initialize_app(cred_obj, {
        'databaseURL': "https://projectappdb-c6d88-default-rtdb.firebaseio.com/"
    })

def add_test_orders():
    """Add some test orders to Firebase for testing the 24/7 service"""
    
    print("🧪 Adding test orders to Firebase...")
    
    userRef = db.reference("/NewOrder")
    
    # Sample test orders
    test_orders = {
        'user001': "https://www.amazon.com/dp/B0CG5JWPJM",  # USB-C Cable
        'user002': "https://www.amazon.com/dp/B07CMS5Q6P",  # Gaming Mouse
        'user003': "https://www.amazon.com/dp/B08N5WRWNW",  # Another product
    }
    
    try:
        userRef.update(test_orders)
        print("✅ Successfully added test orders:")
        for userId, url in test_orders.items():
            print(f"   {userId}: {url}")
        
        print("\n📊 Current orders in Firebase:")
        current_orders = userRef.get()
        if current_orders:
            for userId, url in current_orders.items():
                print(f"   {userId}: {url}")
        else:
            print("   No orders found")
            
    except Exception as e:
        print(f"❌ Error adding test orders: {e}")

def check_service_status():
    """Check the current status of orders and data"""
    
    print("\n🔍 Checking Service Status:")
    print("=" * 40)
    
    # Check pending orders
    userRef = db.reference("/NewOrder")
    pending_orders = userRef.get()
    
    print(f"📥 Pending Orders: {len(pending_orders) if pending_orders else 0}")
    if pending_orders:
        for userId, url in pending_orders.items():
            print(f"   - {userId}: {url[:50]}...")
    
    # Check completed data
    dataRef = db.reference("/Data")
    completed_data = dataRef.get()
    
    print(f"📦 Completed Orders: {len(completed_data) if completed_data else 0}")
    if completed_data:
        for userId, data in completed_data.items():
            print(f"   - {userId}: {data.get('title', 'Unknown')[:50]}...")

if __name__ == "__main__":
    print("🚀 Firebase Service Test Tool")
    print("=" * 40)
    
    while True:
        print("\nOptions:")
        print("1. Add test orders")
        print("2. Check service status")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            add_test_orders()
        elif choice == '2':
            check_service_status()
        elif choice == '3':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1, 2, or 3.")
