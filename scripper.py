import requests
import re
import json
from dataclasses  import dataclass,fields,asdict
from bs4 import BeautifulSoup
import logging
from urllib.parse import urlencode


logging.basicConfig(level=logging.INFO)
logger=logging.getLogger(__name__)

APT_KEY="add13cef-2341-4dbc-9768-7c44da086270"

@dataclass
class  ProductData:
    userId:str=""
    name:str=""
    title:str=""
    description:str=""
    url:str=""
    imageUrl:str=""
    pricing_unit:str="$"
    price: float=None
    rating: float=None


    def __post_init__(self):
        self.check_string_fields()

    def check_string_fields(self):
        """Validate and clean string fields in the ProductData object"""
        try:
            for field in fields(self):
                
                if isinstance(getattr(self, field.name), str):
                    
                    if getattr(self, field.name) == "":
                        setattr(self, field.name, f"NO {field.name}")
                        continue
                    
                    value = getattr(self, field.name)
                    if value:
                        setattr(self, field.name, value.strip())
        except Exception as e:
            logger.warning(f"Error in check_string_fields: {e}")

def get_scrapeous_url(url, location="sa"):
    try:
        if not url or not isinstance(url, str):
            raise ValueError("Invalid URL provided")

        payload = {
            "api_key": APT_KEY,
            "url": url,
            "country": location
        }
        proxy_url = "https://proxy.scrapeops.io/v1/?" + urlencode(payload)
        return proxy_url
    except Exception as e:
        logger.error(f"Failed to generate proxy URL: {e}")
        raise


def extract_price_from_text(price_text):
    try:
        if not price_text or not isinstance(price_text, str):
            return 0.0

        
        clean_text = price_text.replace('\xa0', ' ').strip()

        
        price_match = re.search(r'[\d,]+\.?\d*', clean_text)

        if price_match:
            price_str = price_match.group().replace(',', '')
            try:
                return float(price_str)
            except (ValueError, TypeError):
                return 0.0
        return 0.0
    except Exception as e:
        logger.warning(f"Failed to extract price from text '{price_text}': {e}")
        return 0.0


def scrape_single_product_page(url, userId="",location="sa", retries=3):
    if not url or not isinstance(url, str):
        logger.error("Invalid URL provided")
        return None

    tries = 0
    success = False

    try:
        proxy_url = get_scrapeous_url(url, location=location)
    except Exception as e:
        logger.error(f"Failed to generate proxy URL: {e}")
        return None

    while tries < retries and not success:
        try:
            resp = requests.get(proxy_url, timeout=30)
            logger.info(f"Response status code: {resp.status_code}")

            if resp.status_code == 200:
                logger.info("Successfully fetched page")

                try:
                    soup = BeautifulSoup(resp.text, "html.parser")
                except Exception as e:
                    logger.error(f"Failed to parse HTML: {e}")
                    tries += 1
                    continue

                
                try:
                    
                    title_element = soup.find("span", {"id": "productTitle"})
                    title = title_element.get_text().strip() if title_element else "No title found"

                    
                    try:
                        asin = url.split('/dp/')[-1].split('/')[0] if '/dp/' in url else "Unknown ASIN"
                        
                        asin = asin.split('?')[0].split('/')[0]
                    except Exception:
                        asin = "Unknown ASIN"

                    
                    description = ""
                    try:
                        
                        feature_list = soup.find("div", {"id": "feature-bullets"})
                        if feature_list:
                            features = feature_list.find_all("span", class_="a-list-item")
                            if features:
                                valid_features = [feat.get_text().strip() for feat in features[:3] if feat.get_text().strip()]
                                description = " | ".join(valid_features)

                        
                        if not description:
                            desc_elements = soup.find_all("div", class_="a-section a-spacing-medium")
                            for desc_elem in desc_elements:
                                spans = desc_elem.find_all("span")
                                if spans and len(spans) > 1:
                                    span_texts = [span.get_text().strip() for span in spans[:2] if span.get_text().strip()]
                                    description = " ".join(span_texts)
                                    break
                    except Exception as e:
                        logger.warning(f"Failed to extract description: {e}")
                        description = "No description"

                    
                    imageUrl = ""
                    try:
                        
                        img_element = soup.find("img", {"id": "landingImage"})
                        if not img_element:
                            img_element = soup.find("img", {"data-old-hires": True})
                        if not img_element:
                            img_element = soup.find("img", {"data-a-dynamic-image": True})
                        if not img_element:
                            
                            img_element = soup.find("div", {"id": "imgTagWrapperId"})
                            if img_element:
                                img_element = img_element.find("img")

                        if img_element:
                            
                            imageUrl = (img_element.get("data-old-hires") or
                                      img_element.get("src") or
                                      img_element.get("data-src") or
                                      img_element.get("data-a-dynamic-image", ""))

                            
                            if imageUrl.startswith('{'):
                                try:
                                    img_data = json.loads(imageUrl)
                                    if img_data:
                                        imageUrl = list(img_data.keys())[0]
                                except:
                                    imageUrl = ""
                    except Exception as e:
                        logger.warning(f"Failed to extract image URL: {e}")
                        imageUrl = "No imageUrl"

                    
                    price = 0.0
                    pricing_unit = "$"

                    try:
                        price_element = soup.find("span", class_="a-price-whole")
                        fraction_element = soup.find("span", class_="a-price-fraction")
                        symbol_element = soup.find("span", class_="a-price-symbol")

                        pricing_unit = symbol_element.get_text() if symbol_element else "$"

                        if price_element:
                            whole_price = price_element.get_text().replace(',', '').replace('.', '')
                            fraction_price = fraction_element.get_text() if fraction_element else "00"
                            try:
                                price = float(f"{whole_price}.{fraction_price}")
                            except (ValueError, TypeError):
                                price = 0.0
                        else:
                            
                            price_span = soup.find("span", class_="a-offscreen")
                            if price_span:
                                price = extract_price_from_text(price_span.get_text())
                            else:
                                price = 0.0
                    except Exception as e:
                        logger.warning(f"Failed to extract price: {e}")
                        price = 0.0

                    
                    rating = 0.0
                    try:
                        rating_element = soup.find("span", class_="a-icon-alt")
                        if rating_element:
                            rating_text = rating_element.get_text()
                            rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                            rating = float(rating_match.group(1)) if rating_match else 0.0
                    except Exception as e:
                        logger.warning(f"Failed to extract rating: {e}")
                        rating = 0.0

                    
                    
                    if title and title != "No title found":
                        try:
                            product = ProductData(
                                userId=userId,
                                name=asin,
                                title=title,
                                description=description,
                                url=url,
                                pricing_unit=pricing_unit,
                                imageUrl=imageUrl,
                                price=price,
                                rating=rating
                            )
                            logger.info(f"Successfully extracted product: {title[:50]}...")
                            
                            product_dict = asdict(product)
                            return json.dumps(product_dict, ensure_ascii=False, indent=2)
                        except Exception as e:
                            logger.error(f"Failed to create ProductData object: {e}")
                            return None
                    else:
                        logger.warning("Could not extract valid product information from the page")
                        return None

                except Exception as e:
                    logger.error(f"Failed to extract product data: {e}")
                    tries += 1
                    continue

                success = True
            else:
                logger.warning(f"Failed to scrape the page, Status code {resp.status_code}")
                tries += 1
                continue

        except requests.exceptions.Timeout:
            logger.warning(f"Request timeout on attempt {tries + 1}")
            tries += 1
        except requests.exceptions.RequestException as e:
            logger.warning(f"Request failed on attempt {tries + 1}: {e}")
            tries += 1
        except Exception as e:
            logger.error(f"Unexpected error on attempt {tries + 1}: {e}")
            tries += 1

    if not success:
        logger.error(f"Failed to scrape page after {retries} attempts")
        return None

    return None



def url_scraper(url="", userId="",location="sa", retries=3):
    try:
        if not url or url == "":
            logger.error("Please provide a valid URL to scrape")
            return None

        
        if not isinstance(url, str) or not url.startswith(('http://', 'https://')):
            logger.error("Invalid URL format. URL must start with http:// or https://")
            return None

        
        if 'amazon' not in url.lower():
            logger.warning("URL does not appear to be an Amazon URL")

        return scrape_single_product_page(url,userId=userId, location=location, retries=retries)

    except Exception as e:
        logger.error(f"Error in url_scraper: {e}")
        return None








if __name__ == "__main__":
    try:
        
        TARGET_URL = "https://www.amazon.com/-/ar/dp/B0CG5JWPJM/143-2298321-2384539?psc=1"  
        MAX_RETRIES = 3
        LOCATION = "sa"

        print(f"Scraping URL: {TARGET_URL}")

        
        result = url_scraper(TARGET_URL, location=LOCATION, retries=MAX_RETRIES)

        if result:
            print("✅ Scraping successful!")
            print("📄 Product Data (JSON):")
            print(result)

            
            try:
                product_data = json.loads(result)
                print(f"\n📋 Quick Summary:")
                print(f"Product: {product_data.get('title', 'N/A')}")
                print(f"ASIN: {product_data.get('name', 'N/A')}")
                print(f"Price: {product_data.get('price', 'N/A')}")
                print(f"Rating: {product_data.get('rating', 'N/A')}")
                print(f"Image URL: {product_data.get('imageUrl', 'N/A')}")
            except json.JSONDecodeError as e:
                print(f"Error parsing JSON: {e}")
        else:
            print("❌ Scraping failed - returned None")

    except Exception as e:
        logger.error(f"Error in main execution: {e}")
        print(f"❌ Application error: {e}")
