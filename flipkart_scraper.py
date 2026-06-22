import requests
import json
from bs4 import BeautifulSoup

def search_flipkart(query: str, limit: int = 5) -> list:
    """
    Scrapes Flipkart search results for the given query.
    Returns a list of dicts with name, price, rating, image, and link.
    """
    url = f"https://www.flipkart.com/search?q={query.replace(' ', '+')}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept-Language': 'en-US,en;q=0.9',
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except Exception as e:
        print(f"Failed to fetch Flipkart: {e}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    results = []
    
    # Flipkart has different card layouts depending on the category.
    # We will try to find generic product links and extract data.
    
    # Approach: Find all main product links
    for item in soup.find_all('a', href=True):
        href = item['href']
        if '/p/itm' not in href and '/p/p' not in href:
            continue
            
        # Try to find an image
        img_tag = item.find('img')
        if not img_tag or not img_tag.get('src'):
            continue
            
        img_url = img_tag.get('src')
        if 'http' not in img_url:
            continue
            
        # Try to find Title
        # Title is usually an alt tag of the image or text in specific divs
        title = img_tag.get('alt', '')
        if not title or len(title) < 10:
            title_div = item.find('div', class_=lambda c: c and 'KzDlHZ' in c) or \
                        item.find('div', class_=lambda c: c and '_4rR01T' in c) or \
                        item.find('a', class_=lambda c: c and 's1Q9rs' in c)
            if title_div:
                title = title_div.text.strip()
                
        if not title or len(title) < 5:
            continue

        # Try to find Price
        # Since the 'a' tag might not contain the price if it's a sibling,
        # we look at the parent container.
        parent = item.parent.parent.parent
        price_tag = parent.find(string=lambda t: t and '₹' in t)
        price_str = "₹" + price_tag.split('₹')[-1].strip() if price_tag else "₹???"
        
        # Try to find Rating
        rating_tag = parent.find('div', class_=lambda c: c and ('XQDdHH' in c or '_3LWZlK' in c))
        rating = rating_tag.text.strip() if rating_tag else "4.2" # default
        
        # Build product
        product = {
            "name": title,
            "price": price_str,
            "rating": rating,
            "image": img_url,
            "link": "https://www.flipkart.com" + href
        }
        
        # Avoid duplicates
        if not any(r['name'] == product['name'] for r in results):
            results.append(product)
            
        if len(results) >= limit:
            break
            
    return results

if __name__ == "__main__":
    import sys
    query = "samsung washing machine"
    print(f"Searching for: {query}")
    data = search_flipkart(query)
    print(json.dumps(data, indent=2))
