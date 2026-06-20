"""
JARVIS Shopping & Order Module
Order from Amazon, Flipkart, Meesho, McDonald's, and other platforms
Voice and text command support - DEMO MODE (no actual orders)
"""

import sys
import json
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))


class ShoppingAssistant:
    """
    Shopping assistant for multiple platforms
    Supports: Amazon, Flipkart, Meesho, McDonald's, and more
    
    NOTE: DEMO MODE - Does not place actual orders
    """
    
    def __init__(self):
        self.platforms = {
            "amazon": {
                "name": "Amazon",
                "website": "https://www.amazon.com",
                "app": "com.amazon.mShop.android",
                "supported": True
            },
            "flipkart": {
                "name": "Flipkart",
                "website": "https://www.flipkart.com",
                "app": "com.flipkart.android",
                "supported": True
            },
            "meesho": {
                "name": "Meesho",
                "website": "https://www.meesho.com",
                "app": "com.meesho.supply",
                "supported": True
            },
            "mcdonalds": {
                "name": "McDonald's",
                "website": "https://www.mcdonalds.com",
                "app": "com.mcdonalds.app",
                "supported": True
            },
            "swiggy": {
                "name": "Swiggy",
                "website": "https://www.swiggy.com",
                "app": "in.swiggy.android",
                "supported": True
            },
            "zomato": {
                "name": "Zomato",
                "website": "https://www.zomato.com",
                "app": "com.application.zomato",
                "supported": True
            }
        }
        
        self.cart = []
        self.order_history = self._load_order_history()
        self.demo_mode = True  # DEMO MODE - No actual orders
    
    def _load_order_history(self):
        """Load order history from file"""
        history_file = Path(__file__).parent / "data" / "order_history.json"
        if history_file.exists():
            try:
                with open(history_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return []
    
    def execute_order(self, command: str) -> str:
        """
        Execute shopping/order command
        
        Commands:
        - "order [product] from [platform]"
        - "order [food] from [restaurant]"
        - "add [product] to cart"
        - "view cart"
        - "checkout"
        - "order history"
        """
        command_lower = command.lower().strip()
        
        # Order product
        if "order" in command_lower or "buy" in command_lower or "purchase" in command_lower:
            return self._handle_order(command_lower)
        
        # Add to cart
        if "add to cart" in command_lower or "add" in command_lower:
            return self._handle_add_to_cart(command_lower)
        
        # View cart
        if "view cart" in command_lower or "show cart" in command_lower or "cart" in command_lower:
            return self._handle_view_cart()
        
        # Checkout
        if "checkout" in command_lower or "place order" in command_lower:
            return self._handle_checkout()
        
        # Order history
        if "history" in command_lower or "orders" in command_lower:
            return self._handle_order_history()
        
        # Clear cart
        if "clear cart" in command_lower or "empty cart" in command_lower:
            self.cart = []
            return "🛒 Cart cleared"
        
        return f"Sorry, I don't understand that shopping command. Try: 'order iPhone from Amazon' or 'add milk to cart'"
    
    def _handle_order(self, command: str) -> str:
        """Handle direct order command"""
        # Extract product and platform
        product = ""
        platform = None
        
        # Find platform
        for plat_key, plat_info in self.platforms.items():
            if plat_key in command_lower or plat_info["name"].lower() in command:
                platform = plat_key
                break
        
        if not platform:
            # Default to Amazon
            platform = "amazon"
            product = command.replace("order", "").replace("buy", "").replace("purchase", "").replace("from", "").strip()
        else:
            # Extract product name
            product = command.lower().replace(platform, "").replace(self.platforms[platform]["name"].lower(), "")
            product = product.replace("order", "").replace("buy", "").replace("purchase", "").replace("from", "").strip()
        
        if not product:
            return "Please specify what you want to order. Example: 'order iPhone from Amazon'"
        
        # Create order (DEMO MODE)
        order = {
            "id": f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "product": product,
            "platform": platform,
            "platform_name": self.platforms[platform]["name"],
            "timestamp": datetime.now().isoformat(),
            "status": "DEMO - Not Placed",
            "payment": "Cash on Delivery (Demo)",
            "estimated_delivery": "2-3 days (estimated)"
        }
        
        # Add to cart for checkout
        self.cart.append(order)
        
        # Demo response
        response = f"🛍️ ORDER CREATED (DEMO MODE)\n"
        response += "=" * 40 + "\n"
        response += f"📦 Product: {product}\n"
        response += f"🏪 Platform: {self.platforms[platform]['name']}\n"
        response += f"🆔 Order ID: {order['id']}\n"
        response += f"💳 Payment: Cash on Delivery\n"
        response += f"📅 Delivery: {order['estimated_delivery']}\n"
        response += "=" * 40 + "\n"
        response += f"⚠️ NOTE: This is DEMO MODE. No actual order placed.\n"
        response += f"To place real orders, API integration required."
        
        return response
    
    def _handle_add_to_cart(self, command: str) -> str:
        """Handle add to cart command"""
        # Extract product name
        product = command.lower().replace("add to cart", "").replace("add", "").strip()
        
        if not product:
            return "Please specify what to add to cart"
        
        # Add to cart
        cart_item = {
            "id": f"CART-{len(self.cart) + 1}",
            "product": product,
            "platform": "amazon",  # Default
            "timestamp": datetime.now().isoformat()
        }
        
        self.cart.append(cart_item)
        
        return f"✅ Added '{product}' to cart\n🛒 Cart items: {len(self.cart)}"
    
    def _handle_view_cart(self) -> str:
        """Handle view cart command"""
        if not self.cart:
            return "🛒 Your cart is empty"
        
        response = "🛒 SHOPPING CART\n"
        response += "=" * 40 + "\n"
        
        for i, item in enumerate(self.cart, 1):
            response += f"{i}. {item['product']}\n"
            if 'platform' in item:
                response += f"   Platform: {item.get('platform_name', item['platform'])}\n"
            if 'id' in item:
                response += f"   ID: {item['id']}\n"
            response += "\n"
        
        response += f"Total items: {len(self.cart)}\n"
        response += "\nSay 'checkout' to place orders"
        
        return response
    
    def _handle_checkout(self) -> str:
        """Handle checkout command"""
        if not self.cart:
            return "🛒 Your cart is empty. Add items first!"
        
        response = "💳 CHECKOUT (DEMO MODE)\n"
        response += "=" * 40 + "\n"
        
        for item in self.cart:
            response += f"📦 {item['product']}\n"
            if 'platform_name' in item:
                response += f"   From: {item['platform_name']}\n"
            response += f"   Payment: Cash on Delivery (Demo)\n\n"
        
        response += "=" * 40 + "\n"
        response += f"📊 Total Orders: {len(self.cart)}\n"
        response += f"💳 Payment Method: Cash on Delivery\n"
        response += f"📅 Estimated Delivery: 2-3 days\n"
        response += "=" * 40 + "\n"
        response += "⚠️ DEMO MODE: Orders NOT actually placed\n"
        response += "✅ Orders saved to history for reference"
        
        # Save to order history
        for item in self.cart:
            item['status'] = 'DEMO - Not Placed'
            self.order_history.append(item)
        
        # Save order history
        self._save_order_history()
        
        # Clear cart
        self.cart = []
        
        return response
    
    def _handle_order_history(self) -> str:
        """Handle order history command"""
        if not self.order_history:
            return "📋 No order history"
        
        response = "📋 ORDER HISTORY\n"
        response += "=" * 40 + "\n"
        
        # Show last 10 orders
        recent_orders = self.order_history[-10:]
        
        for i, order in enumerate(reversed(recent_orders), 1):
            response += f"{i}. {order['product']}\n"
            response += f"   Date: {order.get('timestamp', 'Unknown')[:10]}\n"
            response += f"   Status: {order.get('status', 'Unknown')}\n\n"
        
        response += f"Total orders: {len(self.order_history)}"
        
        return response
    
    def _save_order_history(self):
        """Save order history to file"""
        history_file = Path(__file__).parent / "data" / "order_history.json"
        try:
            with open(history_file, 'w') as f:
                json.dump(self.order_history, f, indent=2)
        except Exception as e:
            print(f"Error saving order history: {e}")
    
    def get_supported_platforms(self) -> list:
        """Get list of supported platforms"""
        return list(self.platforms.values())


# Test/Demo
if __name__ == "__main__":
    print("=" * 60)
    print("JARVIS Shopping Assistant - Test Mode (DEMO)")
    print("=" * 60)
    
    assistant = ShoppingAssistant()
    
    print(f"\nSupported Platforms: {len(assistant.platforms)}")
    for plat in assistant.platforms.values():
        print(f"  ✅ {plat['name']}: {plat['website']}")
    
    print("\n" + "=" * 60)
    print("Test Commands:")
    print("1. order iPhone 15 from Amazon")
    print("2. order pizza from McDonald's")
    print("3. add milk to cart")
    print("4. view cart")
    print("5. checkout")
    print("6. order history")
    print("=" * 60)
    
    # Run test commands
    test_commands = [
        "order iPhone 15 Pro from Amazon",
        "order Big Mac meal from McDonald's",
        "add Nike shoes from Flipkart",
        "view cart",
        "checkout",
        "order history"
    ]
    
    print("\nRunning test commands...\n")
    for cmd in test_commands:
        print(f"> {cmd}")
        result = assistant.execute_order(cmd)
        print(f"  {result}\n")
        print("-" * 60 + "\n")
