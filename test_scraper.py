#!/usr/bin/env python3

from scripper import url_scraper

def test_scraper():
    print("Testing scraper with various scenarios...")
    
    # Test 1: Empty URL
    print("\n1. Testing with empty URL:")
    result = url_scraper("")
    print(f"Result: {result}")
    
    # Test 2: Invalid URL format
    print("\n2. Testing with invalid URL format:")
    result = url_scraper("not-a-valid-url")
    print(f"Result: {result}")
    
    # Test 3: Non-Amazon URL
    print("\n3. Testing with non-Amazon URL:")
    result = url_scraper("https://www.google.com")
    print(f"Result: {result}")
    
    # Test 4: None input
    print("\n4. Testing with None input:")
    result = url_scraper(None)
    print(f"Result: {result}")
    
    # Test 5: Valid Amazon URL
    print("\n5. Testing with valid Amazon URL:")
    result = url_scraper("https://www.amazon.com/-/ar/dp/B0CG5JWPJM/143-2298321-2384539?psc=1")
    if result:
        print(f"✅ Success! Product: {result.title[:50]}...")
        print(f"ASIN: {result.name}")
        print(f"Price: {result.price}")
    else:
        print("❌ Failed to scrape valid URL")
    
    print("\n🎉 All tests completed without crashing!")

if __name__ == "__main__":
    test_scraper()
