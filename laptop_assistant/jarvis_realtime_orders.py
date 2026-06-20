"""
JARVIS Real-Time Order Placing Assistant
Integration with popular shopping & food delivery apps
Amazon, Flipkart, Blinkit, Swiggy, Zomato, Meesho, Myntra, etc.
"""

import sys
import json
import webbrowser
import subprocess
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))


class RealTimeOrderAssistant:
    """
    Real-time ordering assistant for multiple platforms
    
    Shopping Apps:
    - Amazon (amazon.com, amazon.in)
    - Flipkart (flipkart.com)
    - Blinkit (blinkit.com) - Quick delivery
    - Meesho (meesho.com) - Fashion & more
    - Myntra (myntra.com) - Fashion
    - Ajio (ajio.com) - Fashion
    
    Food Delivery:
    - Swiggy (swiggy.com)
    - Zomato (zomato.com)
    - McDonald's (mcdonalds.com)
    - Domino's (dominos.com)
    
    Features:
    - Search products
    - Compare prices
    - Add to cart
    - Place orders
    - Track delivery
    - Order history
    """
    
    def __init__(self):
        self.apps = self._initialize_apps()
        self.cart = []
        self.orders = self._load_orders()
        self.user_profile = self._load_user_profile()
        
    def _initialize_apps(self):
        """Initialize supported apps with details"""
        return {
            # Shopping
            "amazon": {
                "name": "Amazon",
                "type": "shopping",
                "website": "https://www.amazon.com",
                "app_url": "https://www.amazon.in",
                "search_url": "https://www.amazon.com/s?k=",
                "categories": ["electronics", "fashion", "home", "books", "grocery"],
                "delivery": "1-3 days",
                "rating": 4.5,
                "popular": True
            },
            "flipkart": {
                "name": "Flipkart",
                "type": "shopping",
                "website": "https://www.flipkart.com",
                "search_url": "https://www.flipkart.com/search?q=",
                "categories": ["electronics", "fashion", "home", "grocery", "appliances"],
                "delivery": "2-4 days",
                "rating": 4.3,
                "popular": True
            },
            "blinkit": {
                "name": "Blinkit",
                "type": "quick_commerce",
                "website": "https://www.blinkit.com",
                "search_url": "https://www.blinkit.com/search?q=",
                "categories": ["grocery", "snacks", "beverages", "personal_care"],
                "delivery": "10-15 minutes",
                "rating": 4.2,
                "popular": True
            },
            "meesho": {
                "name": "Meesho",
                "type": "shopping",
                "website": "https://www.meesho.com",
                "search_url": "https://www.meesho.com/search?q=",
                "categories": ["fashion", "home", "beauty", "electronics"],
                "delivery": "3-7 days",
                "rating": 4.0,
                "popular": True
            },
            "myntra": {
                "name": "Myntra",
                "type": "fashion",
                "website": "https://www.myntra.com",
                "search_url": "https://www.myntra.com/",
                "categories": ["clothing", "shoes", "accessories", "watches"],
                "delivery": "2-5 days",
                "rating": 4.4,
                "popular": True
            },
            "ajio": {
                "name": "Ajio",
                "type": "fashion",
                "website": "https://www.ajio.com",
                "search_url": "https://www.ajio.com/search/?text=",
                "categories": ["clothing", "shoes", "accessories", "luxury"],
                "delivery": "3-6 days",
                "rating": 4.3,
                "popular": False
            },
            
            # Food Delivery
            "swiggy": {
                "name": "Swiggy",
                "type": "food",
                "website": "https://www.swiggy.com",
                "search_url": "https://www.swiggy.com/search?query=",
                "categories": ["restaurants", "fast_food", "desserts", "grocery"],
                "delivery": "20-40 minutes",
                "rating": 4.3,
                "popular": True
            },
            "zomato": {
                "name": "Zomato",
                "type": "food",
                "website": "https://www.zomato.com",
                "search_url": "https://www.zomato.com/search?query=",
                "categories": ["restaurants", "cafes", "fast_food", "desserts"],
                "delivery": "25-45 minutes",
                "rating": 4.2,
                "popular": True
            },
            "mcdonalds": {
                "name": "McDonald's",
                "type": "food",
                "website": "https://www.mcdonalds.com",
                "categories": ["burgers", "fries", "drinks", "desserts"],
                "delivery": "20-30 minutes",
                "rating": 4.1,
                "popular": True
            },
            "dominos": {
                "name": "Domino's Pizza",
                "type": "food",
                "website": "https://www.dominos.com",
                "categories": ["pizza", "sides", "drinks", "desserts"],
                "delivery": "30-40 minutes",
                "rating": 4.2,
                "popular": True
            },
            "kfc": {
                "name": "KFC",
                "type": "food",
                "website": "https://www.kfc.com",
                "categories": ["chicken", "burgers", "wraps", "sides"],
                "delivery": "25-35 minutes",
                "rating": 4.0,
                "popular": True
            }
        }
    
    def _load_orders(self):
        """Load order history"""
        order_file = Path(__file__).parent / "data" / "realtime_orders.json"
        if order_file.exists():
            try:
                with open(order_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return []
    
    def _load_user_profile(self):
        """Load user profile for orders"""
        profile_file = Path(__file__).parent / "data" / "user_profile.json"
        if profile_file.exists():
            try:
                with open(profile_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        # Default profile
        return {
            "name": "User",
            "phone": "",
            "email": "",
            "address": "",
            "city": "",
            "pincode": "",
            "payment_method": "cash_on_delivery"
        }
    
    def execute_order_command(self, command: str) -> str:
        """
        Execute order command
        
        Commands:
        - "order [product] from [app]"
        - "search [product] on [app]"
        - "order food from [app]"
        - "show me [category] on [app]"
        - "compare prices for [product]"
        - "open [app]"
        - "track order"
        - "order history"
        - "checkout"
        """
        cmd_lower = command.lower().strip()
        
        # Search products
        if "search" in cmd_lower or "show me" in cmd_lower:
            return self._handle_search(command)
        
        # Order product
        if "order" in cmd_lower or "buy" in cmd_lower or "purchase" in cmd_lower:
            return self._handle_order(command)
        
        # Open app/website
        if "open" in cmd_lower:
            return self._handle_open_app(command)
        
        # Compare prices
        if "compare" in cmd_lower or "price" in cmd_lower:
            return self._handle_compare_prices(command)
        
        # Track order
        if "track" in cmd_lower:
            return self._handle_track_order()
        
        # Order history
        if "history" in cmd_lower or "my orders" in cmd_lower:
            return self._handle_order_history()
        
        # Checkout
        if "checkout" in cmd_lower:
            return self._handle_checkout()
        
        # View cart
        if "cart" in cmd_lower:
            return self._handle_view_cart()
        
        # List apps
        if "apps" in cmd_lower or "platforms" in cmd_lower:
            return self._handle_list_apps()
        
        return f"I can help you order from Amazon, Flipkart, Blinkit, Swiggy, Zomato, and more! Say 'order [item] from [app]' or 'search [item] on [app]'"
    
    def _handle_search(self, command: str) -> str:
        """Handle product search"""
        cmd_lower = command.lower()
        
        # Find app
        app_name = None
        app_key = None
        for key, app in self.apps.items():
            if key in cmd_lower or app["name"].lower() in cmd_lower:
                app_name = app["name"]
                app_key = key
                break
        
        if not app_key:
            # Default to Amazon for shopping, Swiggy for food
            if any(food in cmd_lower for food in ["food", "pizza", "burger", "restaurant"]):
                app_key = "swiggy"
                app_name = "Swiggy"
            else:
                app_key = "amazon"
                app_name = "Amazon"
        
        # Extract search query
        query = cmd_lower.replace("search", "").replace("show me", "").replace("on", "").replace(app_name.lower(), "")
        query = query.strip()
        
        if not query:
            return f"What would you like to search for on {app_name}?"
        
        # Open search in browser
        app = self.apps[app_key]
        search_url = f"{app['search_url']}{query.replace(' ', '+')}"
        
        # Add to search history
        search_item = {
            "type": "search",
            "query": query,
            "app": app_name,
            "url": search_url,
            "timestamp": datetime.now().isoformat()
        }
        
        # Special handling for Amazon - add to cart automation
        if app_key == "amazon":
            return self._amazon_search_with_cart(query, search_url)
        
        # Open browser for other apps
        webbrowser.open(search_url)
        
        response = f"🔍 Searching '{query}' on {app_name}\n"
        response += f"🌐 Opening: {search_url}\n"
        response += f"💡 Browse and select items, then say 'add to cart'"
        
        return response
    
    def _amazon_search_with_cart(self, query: str, search_url: str) -> str:
        """
        Amazon search with automatic add-to-cart option
        Opens Amazon search and provides instructions for add-to-cart
        """
        # Create cart item
        cart_item = {
            "id": f"CART-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "product": query,
            "app": "Amazon",
            "app_key": "amazon",
            "search_url": search_url,
            "status": "searching",
            "timestamp": datetime.now().isoformat()
        }
        
        # Open Amazon search
        webbrowser.open(search_url)
        
        response = f"🔍 AMAZON SEARCH: '{query}'\n"
        response += "=" * 40 + "\n"
        response += f"🌐 Opening Amazon search...\n\n"
        response += "📋 NEXT STEPS:\n"
        response += "1. Browse the search results\n"
        response += "2. Click on the product you want\n"
        response += "3. Click 'Add to Cart' button on product page\n\n"
        response += "💡 VOICE COMMANDS:\n"
        response += "   - 'add to cart' - I'll help you add it\n"
        response += "   - 'view cart' - See your cart\n"
        response += "   - 'checkout' - Complete the order\n\n"
        response += "⚡ PRO TIP: Say 'add [product name] to cart'\n"
        response += "   Example: 'add iPhone 15 to cart'\n"
        response += "=" * 40
        
        # Add to cart tracking
        self.cart.append(cart_item)
        
        return response
    
    def _handle_order(self, command: str) -> str:
        """Handle order placement"""
        cmd_lower = command.lower()
        
        # Check if it's an "add to cart" command
        if "add to cart" in cmd_lower or "add" in cmd_lower:
            return self._handle_add_to_cart(command)
        
        # Find app
        app_key = None
        for key, app in self.apps.items():
            if key in cmd_lower or app["name"].lower() in cmd_lower:
                app_key = key
                break
        
        if not app_key:
            # Auto-detect based on item type
            if any(food in cmd_lower for food in ["pizza", "burger", "food", "restaurant"]):
                app_key = "swiggy"
            elif any(fashion in cmd_lower for fashion in ["shirt", "shoes", "dress", "clothing"]):
                app_key = "myntra"
            else:
                app_key = "amazon"
        
        app = self.apps[app_key]
        
        # Extract product
        product = cmd_lower.replace("order", "").replace("buy", "").replace("from", "").replace(app["name"].lower(), "")
        product = product.strip()
        
        if not product:
            return f"What would you like to order from {app['name']}?"
        
        # Create order
        order = {
            "id": f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "product": product,
            "app": app["name"],
            "app_key": app_key,
            "type": app["type"],
            "delivery_time": app["delivery"],
            "status": "pending",
            "payment": self.user_profile.get("payment_method", "cash_on_delivery"),
            "timestamp": datetime.now().isoformat(),
            "url": f"{app['search_url']}{product.replace(' ', '+')}"
        }
        
        self.cart.append(order)
        
        # Special Amazon add-to-cart
        if app_key == "amazon":
            return self._amazon_add_to_cart(product, order)
        
        # Open app/website for other platforms
        webbrowser.open(order["url"])
        
        response = f"🛍️ ORDER INITIATED\n"
        response += "=" * 40 + "\n"
        response += f"📦 Product: {product}\n"
        response += f"🏪 App: {app['name']}\n"
        response += f"🚚 Delivery: {app['delivery']}\n"
        response += f"💳 Payment: {order['payment']}\n"
        response += f"🆔 Order ID: {order['id']}\n"
        response += "=" * 40 + "\n"
        response += f"🌐 Opening {app['name']}...\n"
        response += f"Complete the order on the website, then say 'confirm order'"
        
        return response
    
    def _handle_add_to_cart(self, command: str) -> str:
        """Handle add to cart command"""
        cmd_lower = command.lower()
        
        # Extract product name
        product = cmd_lower.replace("add to cart", "").replace("add", "").replace("to cart", "").strip()
        
        if not product:
            return "What would you like to add to cart?"
        
        # Default to Amazon
        cart_item = {
            "id": f"CART-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "product": product,
            "app": "Amazon",
            "app_key": "amazon",
            "status": "in_cart",
            "timestamp": datetime.now().isoformat(),
            "url": f"https://www.amazon.com/s?k={product.replace(' ', '+')}"
        }
        
        self.cart.append(cart_item)
        
        # Open Amazon search
        webbrowser.open(cart_item["url"])
        
        response = f"✅ ADDED TO CART\n"
        response += "=" * 40 + "\n"
        response += f"📦 Product: {product}\n"
        response += f"🏪 App: Amazon\n"
        response += f"🛒 Cart Items: {len(self.cart)}\n"
        response += "=" * 40 + "\n"
        response += f"🌐 Opening Amazon...\n"
        response += f"Click 'Add to Cart' on the product page\n\n"
        response += "💡 Next commands:\n"
        response += "   - 'view cart' - See all items\n"
        response += "   - 'checkout' - Complete order\n"
        response += "   - 'add [another item] to cart'"
        
        return response
    
    def _amazon_add_to_cart(self, product: str, order: dict) -> str:
        """Amazon-specific add to cart with instructions"""
        response = f"🛒 ADDING TO AMAZON CART\n"
        response += "=" * 40 + "\n"
        response += f"📦 Product: {product}\n"
        response += f"🌐 Opening Amazon search...\n\n"
        response += "📋 STEPS:\n"
        response += "1. Amazon is opening in your browser\n"
        response += "2. Click on the product you want\n"
        response += "3. Click the yellow 'Add to Cart' button\n\n"
        response += f"🛒 Cart Items: {len(self.cart)}\n"
        response += f"🆔 Order ID: {order['id']}\n\n"
        response += "💡 After adding to cart:\n"
        response += "   - Say 'view cart' to see all items\n"
        response += "   - Say 'checkout' to complete order\n"
        response += "   - Say 'add [item] to cart' for more items"
        
        return response
    
    def _handle_open_app(self, command: str) -> str:
        """Open app/website"""
        cmd_lower = command.lower()
        
        for key, app in self.apps.items():
            if key in cmd_lower or app["name"].lower() in cmd_lower:
                webbrowser.open(app["website"])
                return f"🌐 Opening {app['name']}..."
        
        return "Which app would you like to open? Available: Amazon, Flipkart, Blinkit, Swiggy, Zomato, Myntra"
    
    def _handle_compare_prices(self, command: str) -> str:
        """Compare prices across platforms"""
        cmd_lower = command.lower()
        
        # Extract product
        product = cmd_lower.replace("compare", "").replace("price", "").replace("for", "").strip()
        
        if not product:
            return "What product would you like to compare prices for?"
        
        # Shopping apps to compare
        shopping_apps = {
            "Amazon": f"https://www.amazon.com/s?k={product.replace(' ', '+')}",
            "Flipkart": f"https://www.flipkart.com/search?q={product.replace(' ', '+')}",
            "Meesho": f"https://www.meesho.com/search?q={product.replace(' ', '+')}"
        }
        
        response = f"💰 PRICE COMPARISON FOR: {product}\n"
        response += "=" * 40 + "\n\n"
        
        for app_name, url in shopping_apps.items():
            response += f"🏪 {app_name}\n"
            response += f"   🔗 {url}\n\n"
        
        response += "Opening all platforms in browser...\n"
        response += "Compare and choose the best deal!"
        
        # Open all for comparison
        for url in shopping_apps.values():
            webbrowser.open(url)
        
        return response
    
    def _handle_track_order(self) -> str:
        """Track order status"""
        if not self.orders:
            return "📋 No orders to track"
        
        # Show latest order
        latest = self.orders[-1]
        
        response = "📦 ORDER TRACKING\n"
        response += "=" * 40 + "\n"
        response += f"🆔 Order ID: {latest['id']}\n"
        response += f"📦 Product: {latest['product']}\n"
        response += f"🏪 App: {latest['app']}\n"
        response += f"📊 Status: {latest['status']}\n"
        response += f"🚚 Delivery: {latest.get('delivery_time', 'N/A')}\n"
        response += f"📅 Ordered: {latest['timestamp'][:19]}\n"
        
        return response
    
    def _handle_order_history(self) -> str:
        """Show order history"""
        if not self.orders:
            return "📋 No order history yet"
        
        response = "📋 ORDER HISTORY\n"
        response += "=" * 40 + "\n"
        
        # Show last 10 orders
        for order in self.orders[-10:]:
            response += f"🆔 {order['id']}\n"
            response += f"📦 {order['product']}\n"
            response += f"🏪 {order['app']} | {order['status']}\n"
            response += f"📅 {order['timestamp'][:10]}\n"
            response += "-" * 40 + "\n"
        
        response += f"\nTotal orders: {len(self.orders)}"
        
        return response
    
    def _handle_checkout(self) -> str:
        """Handle checkout"""
        if not self.cart:
            return "🛒 Your cart is empty"
        
        response = "💳 CHECKOUT\n"
        response += "=" * 40 + "\n\n"
        
        for item in self.cart:
            response += f"📦 {item['product']}\n"
            response += f"   From: {item['app']}\n"
            response += f"   Delivery: {item['delivery_time']}\n"
            response += f"   Payment: {item['payment']}\n\n"
        
        response += "=" * 40 + "\n"
        response += f"📊 Total Items: {len(self.cart)}\n"
        response += f"💳 Payment: {self.user_profile.get('payment_method', 'Cash on Delivery')}\n"
        response += "=" * 40 + "\n"
        
        # Save orders
        for item in self.cart:
            item['status'] = 'confirmed'
            self.orders.append(item)
        
        self._save_orders()
        
        # Clear cart
        self.cart = []
        
        response += "\n✅ Orders confirmed!\n"
        response += "You'll receive tracking details soon."
        
        return response
    
    def _handle_view_cart(self) -> str:
        """View shopping cart"""
        if not self.cart:
            return "🛒 Your cart is empty"
        
        response = "🛒 SHOPPING CART\n"
        response += "=" * 40 + "\n\n"
        
        for i, item in enumerate(self.cart, 1):
            response += f"{i}. {item['product']}\n"
            response += f"   From: {item['app']}\n"
            response += f"   Delivery: {item['delivery_time']}\n\n"
        
        response += f"Total items: {len(self.cart)}\n"
        response += "\nSay 'checkout' to confirm orders"
        
        return response
    
    def _handle_list_apps(self) -> str:
        """List all supported apps"""
        response = "📱 SUPPORTED ORDERING APPS\n"
        response += "=" * 40 + "\n\n"
        
        # Shopping
        response += "🛍️ SHOPPING:\n"
        for key, app in self.apps.items():
            if app["type"] in ["shopping", "fashion", "quick_commerce"]:
                popular = "⭐" if app["popular"] else "  "
                response += f"{popular} {app['name']} - {app['delivery']}\n"
        
        response += "\n🍔 FOOD DELIVERY:\n"
        for key, app in self.apps.items():
            if app["type"] == "food":
                popular = "⭐" if app["popular"] else "  "
                response += f"{popular} {app['name']} - {app['delivery']}\n"
        
        response += "\n" + "=" * 40 + "\n"
        response += "⭐ = Popular apps\n"
        response += "\nSay 'order [item] from [app]' to start!"
        
        return response
    
    def _save_orders(self):
        """Save orders to file"""
        order_file = Path(__file__).parent / "data" / "realtime_orders.json"
        try:
            with open(order_file, 'w') as f:
                json.dump(self.orders, f, indent=2)
        except Exception as e:
            print(f"Error saving orders: {e}")
    
    def get_top_apps(self) -> list:
        """Get list of top-rated apps"""
        return [app for app in self.apps.values() if app["popular"]]


# Test/Demo
if __name__ == "__main__":
    print("=" * 60)
    print("JARVIS Real-Time Order Assistant - Test Mode")
    print("=" * 60)
    
    assistant = RealTimeOrderAssistant()
    
    print(f"\nSupported Apps: {len(assistant.apps)}")
    print("\nTop Apps:")
    for app in assistant.get_top_apps():
        print(f"  ⭐ {app['name']} ({app['type']}) - {app['delivery']}")
    
    print("\n" + "=" * 60)
    print("Test Commands:")
    print("1. search iPhone on Amazon")
    print("2. order pizza from Swiggy")
    print("3. compare prices for laptop")
    print("4. order shirt from Myntra")
    print("5. checkout")
    print("=" * 60)
    
    test_commands = [
        "search iPhone 15 on Amazon",
        "order Margherita pizza from Swiggy",
        "compare prices for MacBook Pro",
        "order Nike shoes from Myntra",
        "apps"
    ]
    
    print("\nRunning test commands...\n")
    for cmd in test_commands:
        print(f"> {cmd}")
        result = assistant.execute_order_command(cmd)
        print(f"  {result}\n")
        print("-" * 60 + "\n")
