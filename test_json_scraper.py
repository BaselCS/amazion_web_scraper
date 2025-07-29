#!/usr/bin/env python3

import json
from scripper import url_scraper

def test_json_scraper():
    """Test the scraper and demonstrate JSON usage"""
    
    print("🧪 Testing Amazon Product Scraper with JSON Output")
    print("=" * 50)
    
    # Test URL
    test_url = "https://www.amazon.com/-/ar/dp/B0CG5JWPJM/143-2298321-2384539?psc=1"
    
    # Call the scraper
    result = url_scraper(test_url)
    
    if result:
        print("✅ Scraping successful!")
        print("\n📄 Raw JSON Output:")
        print("-" * 30)
        print(result)
        
        # Parse JSON to work with data
        try:
            product_data = json.loads(result)
            
            print("\n📋 Parsed Product Information:")
            print("-" * 35)
            print(f"🏷️  Name (ASIN): {product_data['name']}")
            print(f"📝 Title: {product_data['title'][:80]}...")
            print(f"💰 Price: {product_data['price']}")
            print(f"⭐ Rating: {product_data['rating']}")
            print(f"🖼️  Image URL: {product_data['imageUrl']}")
            print(f"🔗 Product URL: {product_data['url']}")
            print(f"📄 Description: {product_data['description'][:100]}...")
            
            # Example of how to use in an application
            print("\n💡 Example Usage in Application:")
            print("-" * 35)
            print("# Save to database")
            print(f"db.products.insert_one({json.dumps(product_data, ensure_ascii=False, indent=2)})")
            
            print("\n# Send to API")
            print("import requests")
            print("response = requests.post('https://api.example.com/products', json=product_data)")
            
            print("\n# Save to file")
            print("with open('product.json', 'w', encoding='utf-8') as f:")
            print("    json.dump(product_data, f, ensure_ascii=False, indent=2)")
            
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing JSON: {e}")
    else:
        print("❌ Scraping failed")

if __name__ == "__main__":
    test_json_scraper()
