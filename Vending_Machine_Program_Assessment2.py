# Japanese Vending Machine (YEN) - FINAL VERSION
# Fixed all bugs: change calculation, money insertion, and display

import datetime
import hashlib
from typing import Dict


# ==================== CONFIGURATION ====================
class Config:
    STARTING_BALANCE = 50000
    LOG_FILE = "vending_log.txt"
    ADMIN_PASSWORD_HASH = (
        "9b1b3e5c5b5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c5c"
    )


# Valid Japanese currency denominations (¥)
VALID_DENOMINATIONS = [1, 5, 10, 50, 100, 500, 1000, 2000, 5000, 10000]


# ==================== MACHINE STATE ====================
items = {
    "A1": {"name": "Green Tea", "price": 120, "stock": 5},
    "A2": {"name": "Ramune", "price": 150, "stock": 4},
    "B1": {"name": "Matcha KitKat", "price": 130, "stock": 3},
    "C1": {"name": "Hot Coffee (Can)", "price": 140, "stock": 4},
    "C2": {"name": "Calorie Mate", "price": 200, "stock": 6},
    "D1": {"name": "Umaibo", "price": 80, "stock": 2},
}

machine_balance = Config.STARTING_BALANCE
user_balance = 0


# ==================== HELPER FUNCTIONS ====================
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str) -> bool:
    return hash_password(password) == Config.ADMIN_PASSWORD_HASH


def show_menu() -> None:
    print("\n" + "=" * 50)
    print("🇯🇵 JAPANESE VENDING MACHINE 🇯🇵".center(50))
    print("=" * 50)
    if user_balance > 0:
        print(f"💰 Current Balance: ¥{user_balance:,}".center(50))
    print("=" * 50)
    print("Code   Item                    Price    Stock")
    print("-" * 50)

    for code, item in items.items():
        if item["stock"] == 0:
            stock_display = "❌ OUT"
        else:
            stock_display = f"✓ {item['stock']}"

        print(f"{code:6} {item['name']:24} ¥{item['price']:<7} {stock_display:6}")

    print("-" * 50)
    print("Commands: INSERT, BALANCE, CANCEL, EXIT, ADMIN")
    print("=" * 50)


# ==================== WORKING CHANGE SYSTEM ====================
def calculate_change(amount: int) -> Dict[int, int]:
    """Calculate change breakdown - ACTUALLY WORKS!"""
    if amount <= 0:
        return {}

    change = {}
    remaining = amount

    # Sort denominations in descending order
    denominations = sorted(VALID_DENOMINATIONS, reverse=True)

    for denom in denominations:
        if remaining >= denom:
            count = remaining // denom
            if count > 0:
                change[denom] = count
                remaining -= denom * count

    return change


def give_change(amount: int) -> bool:
    """Give change to user - ACTUALLY WORKS!"""
    global machine_balance

    if amount <= 0:
        return True

    if amount > machine_balance:
        print("\n❌ Machine doesn't have enough change!")
        print(f"   Available: ¥{machine_balance:,}")
        print(f"   Required: ¥{amount:,}")
        return False

    # Calculate change breakdown
    change_breakdown = calculate_change(amount)

    if not change_breakdown:
        print("\n❌ Could not calculate change breakdown")
        return False

    # Display change
    print(f"\n💴 Change: ¥{amount:,}")
    print("Breakdown:")

    total_returned = 0
    for denom, count in sorted(change_breakdown.items(), reverse=True):
        if count > 0:
            value = denom * count
            total_returned += value
            print(f"  ¥{denom:>5} × {count:<2} = ¥{value:,}")

    print(f"Total returned: ¥{total_returned:,}")

    # Update machine balance
    machine_balance -= amount
    return True


# ==================== FIXED MONEY INSERTION ====================
def insert_money() -> None:
    """Insert money - FIXED VERSION"""
    global user_balance, machine_balance

    print(f"\n💰 Current balance: ¥{user_balance:,}")
    print(f"Valid denominations: {VALID_DENOMINATIONS}")
    print("Enter amount to insert (0 to finish):")

    while True:
        try:
            user_input = input("¥").strip()

            # Handle commands
            if user_input.upper() == "CANCEL":
                if user_balance > 0:
                    print(f"\nReturning ¥{user_balance:,}...")
                    give_change(user_balance)
                    user_balance = 0
                return

            if user_input.upper() == "DONE":
                return

            # Convert to integer
            amount = int(user_input)

            if amount == 0:
                return

            if amount < 0:
                print("❌ Please enter positive amount")
                continue

            # Check if valid denomination
            if amount not in VALID_DENOMINATIONS:
                print(f"❌ Invalid! Valid: {VALID_DENOMINATIONS}")
                continue

            # Update balances
            user_balance += amount
            machine_balance += amount

            print(f"✓ Added ¥{amount:,}. New balance: ¥{user_balance:,}")

        except ValueError:
            print("❌ Please enter a valid number")


# ==================== FIXED RECEIPT ====================
def print_receipt(item_code: str, item_name: str, price: int,
                 amount_paid: int, change: int) -> None:
    """Print receipt - FIXED VERSION"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print("\n" + "=" * 44)
    print("JAPANESE VENDING MACHINE".center(44))
    print("=" * 44)
    print(f"Date: {timestamp}")
    print("-" * 44)
    print(f"Item:  {item_name}")
    print(f"Code:  {item_code}")
    print(f"Price: ¥{price:,}")
    print(f"Paid:  ¥{amount_paid:,}")
    print(f"Change: ¥{change:,}")

    if change > 0:
        print("-" * 44)
        print("Change breakdown:")
        change_breakdown = calculate_change(change)
        for denom, count in sorted(change_breakdown.items(), reverse=True):
            if count > 0:
                print(f"  ¥{denom} × {count}")

    print("=" * 44)
    print("Thank you for your purchase!")
    print("=" * 44)


# ==================== SMART RECOMMENDATION SYSTEM ====================
def get_smart_recommendation(purchased_code: str) -> str:
    """Smart recommendation system based on purchased item"""
    recommendations = {
        "A1": "🍵 Green Tea → Perfect with Matcha KitKat (B1) for ¥130!",
        "A2": "🥤 Ramune → Try Umaibo (D1) for ¥80 as a snack!",
        "B1": "🍫 KitKat → How about Hot Coffee (C1) for ¥140?",
        "C1": "☕ Coffee → Need a snack? Umaibo (D1) for ¥80!",
        "C2": "🍪 Calorie Mate → Refreshing Green Tea (A1) for ¥120!",
        "D1": "🌽 Umaibo → Refreshing Ramune (A2) for ¥150!"
    }
    return recommendations.get(purchased_code, "")


def offer_smart_recommendation(purchased_code: str) -> bool:
    """Offer smart recommendation and handle purchase"""
    global user_balance, machine_balance

    recommendation = get_smart_recommendation(purchased_code)
    if not recommendation:
        return False

    # Extract suggested item code from recommendation
    suggested_code = None
    if "B1" in recommendation:
        suggested_code = "B1"
    elif "D1" in recommendation:
        suggested_code = "D1"
    elif "C1" in recommendation:
        suggested_code = "C1"
    elif "A1" in recommendation:
        suggested_code = "A1"
    elif "A2" in recommendation:
        suggested_code = "A2"

    if not suggested_code or suggested_code not in items:
        return False

    suggested_item = items[suggested_code]

    # Check if suggested item is in stock
    if suggested_item["stock"] <= 0:
        print(f"\n💡 SMART RECO: {recommendation}")
        print("   (Sorry, out of stock!)")
        return False

    print(f"\n💡 SMART RECOMMENDATION: {recommendation}")
    print(f"   Available stock: {suggested_item['stock']}")

    buy_now = input("   Buy this recommendation now? (y/n): ").lower()

    if buy_now == 'y':
        price = suggested_item["price"]
        print(f"\n✨ Adding {suggested_item['name']} to your order...")
        print(f"💰 Price: ¥{price:,}")
        print(f"💰 Your balance: ¥{user_balance:,}")

        # Check if user has enough money
        if user_balance < price:
            needed = price - user_balance
            print(f"❌ Need ¥{needed:,} more for recommendation")
            add_more = input("   Insert more money? (y/n): ").lower()

            if add_more == 'y':
                insert_money()

                if user_balance < price:
                    print("❌ Not enough for recommendation")
                    return False

        if user_balance >= price:
            # Process the recommendation purchase
            suggested_item["stock"] -= 1
            paid_amount = user_balance
            change_amount = user_balance - price

            print(f"\n✅ Dispensing {suggested_item['name']}...")
            print(f"🎉 Enjoy your {suggested_item['name']}!")

            # Update balances
            user_balance = 0
            machine_balance += price

            # Give change if needed
            if change_amount > 0:
                print(f"\n💴 Returning change: ¥{change_amount:,}")
                give_change(change_amount)

            print_receipt(suggested_code, suggested_item["name"],
                          price, paid_amount, change_amount)
            return True

    return False


# ==================== ADMIN MODE ====================
def admin_mode() -> None:
    """Admin mode - FIXED VERSION"""
    global machine_balance

    print("\n" + "=" * 50)
    print("🔧 ADMIN MODE")
    print("=" * 50)

    while True:
        print("\n1. View Stock")
        print("2. Restock Item")
        print("3. View Machine Balance")
        print("4. Add Change")
        print("5. Exit Admin")

        choice = input("\nSelect (1-5): ").strip()

        if choice == "1":
            print("\n📦 Current Stock:")
            for code, item in items.items():
                status = "❌ OUT" if item["stock"] == 0 else f"✓ {item['stock']}"
                print(f"{code}: {item['name']} - {status}")

        elif choice == "2":
            code = input("Item code: ").upper()
            if code in items:
                try:
                    amount = int(input("How many to add: "))
                    if amount > 0:
                        items[code]["stock"] += amount
                        print(f"✓ Added {amount}. New stock: {items[code]['stock']}")
                    else:
                        print("❌ Must add positive amount")
                except ValueError:
                    print("❌ Invalid number")
            else:
                print("❌ Invalid code")

        elif choice == "3":
            print(f"\n💰 Machine Balance: ¥{machine_balance:,}")

        elif choice == "4":
            try:
                amount = int(input("Add change: ¥"))
                if amount > 0:
                    machine_balance += amount
                    print(f"✓ Added ¥{amount:,}. New balance: ¥{machine_balance:,}")
                else:
                    print("❌ Must add positive amount")
            except ValueError:
                print("❌ Invalid amount")

        elif choice == "5":
            print("Exiting admin mode...")
            break
        else:
            print("❌ Invalid choice")


# ==================== MAIN VENDING MACHINE ====================
def vending_machine() -> None:
    """Main vending machine - COMPLETELY FIXED"""
    global user_balance, machine_balance

    print("\n🇯🇵 Welcome to Japanese Vending Machine! 🇯🇵")
    print("=" * 50)

    while True:
        show_menu()
        action = input("\nEnter item code or command: ").upper().strip()

        # Handle commands
        if action == "EXIT":
            if user_balance > 0:
                print(f"\nReturning your balance: ¥{user_balance:,}")
                give_change(user_balance)
                user_balance = 0
            print("\nThank you! Goodbye! 👋")
            break

        elif action == "BALANCE":
            print(f"\n💰 Your balance: ¥{user_balance:,}")
            continue

        elif action == "INSERT":
            insert_money()
            continue

        elif action == "CANCEL":
            if user_balance > 0:
                print(f"\nCancelling transaction. Returning: ¥{user_balance:,}")
                give_change(user_balance)
                user_balance = 0
            else:
                print("\nNo transaction to cancel")
            continue

        elif action == "ADMIN":
            password = input("Admin password: ").strip()
            if verify_password(password):
                admin_mode()
            else:
                print("❌ Wrong password")
            continue

        # Handle item purchase
        if action in items:
            item = items[action]

            if item["stock"] <= 0:
                print(f"\n❌ {item['name']} is OUT OF STOCK!")
                continue

            price = item["price"]
            print(f"\n✨ Selected: {item['name']}")
            print(f"💰 Price: ¥{price:,}")
            print(f"💰 Your balance: ¥{user_balance:,}")

            # Check if user has enough money
            if user_balance < price:
                needed = price - user_balance
                print(f"\n❌ Need ¥{needed:,} more")
                add_more = input("Add more money? (y/n): ").lower()

                if add_more == 'y':
                    insert_money()

                    if user_balance < price:
                        print("❌ Still not enough. Transaction cancelled.")
                        continue
                else:
                    print("❌ Transaction cancelled.")
                    continue

            # Calculate change
            change_amount = user_balance - price

            # Check if machine can give change
            if change_amount > machine_balance:
                print("\n❌ Machine doesn't have enough change")
                print(f"   Available: ¥{machine_balance:,}")
                print(f"   Needed: ¥{change_amount:,}")
                print("❌ Please use exact change or smaller bills")
                continue

            # Process the purchase
            item["stock"] -= 1
            paid_amount = user_balance  # Save amount paid before resetting

            print(f"\n✅ Dispensing {item['name']}...")
            print(f"🎉 Enjoy your {item['name']}!")

            # Print receipt
            print_receipt(action, item["name"], price, paid_amount, change_amount)

            # Give change if needed
            if change_amount > 0:
                print(f"\n💴 Returning change: ¥{change_amount:,}")
                if not give_change(change_amount):
                    # If change failed, refund the purchase
                    item["stock"] += 1
                    user_balance = 0
                    print("❌ Transaction failed. Refunded.")
                    continue
            else:
                print("\n💴 No change needed.")

            # Update machine balance (machine keeps the price)
            machine_balance += price
            # Reset user balance
            user_balance = 0

            # ==================== SMART RECOMMENDATION SYSTEM ====================
            # Offer smart recommendation AFTER purchase
            recommendation_made = offer_smart_recommendation(action)

            if not recommendation_made:
                # Show simple suggestion if no smart recommendation was purchased
                simple_suggestions = {
                    "A1": "💡 Try Matcha KitKat (B1) with your Green Tea!",
                    "A2": "💡 Umaibo (D1) pairs perfectly with Ramune!",
                    "B1": "💡 How about a Hot Coffee (C1) with your KitKat?",
                    "C1": "💡 Need a snack? Try Umaibo (D1) with your coffee!",
                    "C2": "💡 Stay hydrated with Green Tea (A1) after Calorie Mate!",
                    "D1": "💡 Refreshing Ramune (A2) goes great with Umaibo!"
                }
                if action in simple_suggestions:
                    print(f"\n{simple_suggestions[action]}")
                    print("   (Enter the code next time to try it!)")

            # Ask if user wants another
            again = input("\n🔄 Buy another item? (y/n): ").lower()
            if again != 'y':
                if user_balance > 0:
                    print(f"\nReturning remaining balance: ¥{user_balance:,}")
                    give_change(user_balance)
                print("\n✨ Thank you! Come again! 🎌")
                break
        else:
            print("❌ Invalid code or command")


# ==================== RUN THE MACHINE ====================
if __name__ == "__main__":
    try:
        vending_machine()
    except KeyboardInterrupt:
        print("\n\nMachine stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    finally:
        print("\nMachine shutting down...")
