from expense_tracker import ExpenseTracker
import time

tracker = ExpenseTracker()

def add_expense():
    """Add a new expense."""
    try:
        print("\n--- Add Expense ---")
        amount = float(input("Enter amount: $"))
        category = input("Enter category: ").strip()
        description = input("Enter description (optional): ").strip()
        
        tracker.add_expense(amount, category, description)
        print("✓ Expense added successfully!")
    except ValueError:
        print("✗ Invalid amount. Please enter a number.")
    finally:
        input("\nPress Enter to continue...")

def view_all_expenses():
    """View all expenses."""
    print("\n--- All Expenses ---")
    if not tracker.expenses:
        print("No expenses recorded.")
    else:
        print(f"{'Description':<20} {'Category':<12} {'Amount':<10} {'Date':<12}")
        print("-" * 60)
        for expense in tracker.expenses:
            print(f"{expense.description:<20} {expense.category:<12} ${float(expense.amount):>8.2f} {expense.date or 'N/A':<12}")
    input("\nPress Enter to continue...")

def view_summary():
    """View total expenses."""
    print("\n--- Total Expenses ---")
    
    if not tracker.expenses:
        print("No expenses recorded.")
    else:
        total = tracker.get_total_expenses()
        print(f"Total Expenses: ${float(total):>8.2f}")
    input("\nPress Enter to continue...")

def view_expenses_by_category():
    """View expenses for a specific category."""
    try:
        print("\n--- View by Category ---")
        category = input("Enter category to view: ").strip()
        expenses = tracker.get_expenses_by_category(category)
        
        if not expenses:
            print(f"No expenses found in '{category}' category.")
        else:
            print(f"\nExpenses in '{category}':")
            print(f"{'Description':<20} {'Amount':<10} {'Date':<12}")
            print("-" * 45)
            for expense in expenses:
                print(f"{expense.description:<20} ${float(expense.amount):>8.2f} {expense.date or 'N/A':<12}")
    except Exception as e:
        print(f"✗ Error: {e}")
    finally:
        input("\nPress Enter to continue...")

def search_expenses():
    """Search expenses by criteria."""
    try:
        print("\n--- Search Expenses ---")
        print("Search by: 1) Keyword  2) Amount  3) Category  4) All")
        choice = input("Enter choice (1-4): ").strip()
        
        if choice == '1':
            keyword = input("Enter keyword to search: ").strip()
            results = tracker.search_expenses(keyword=keyword)
        elif choice == '2':
            amount = float(input("Enter amount: $"))
            results = tracker.search_expenses(amount=amount)
        elif choice == '3':
            category = input("Enter category: ").strip()
            results = tracker.search_expenses(category=category)
        elif choice == '4':
            results = tracker.expenses
        else:
            print("✗ Invalid choice.")
            input("\nPress Enter to continue...")
            return
        
        if not results:
            print("No expenses found.")
        else:
            print(f"Found {len(results)} expense(s):")
            print(f"{'Description':<20} {'Category':<12} {'Amount':<10} {'Date':<12}")
            print("-" * 60)
            for expense in results:
                print(f"{expense.description:<20} {expense.category:<12} ${float(expense.amount):>8.2f} {expense.date or 'N/A':<12}")
    except ValueError:
        print("✗ Invalid input.")
    except Exception as e:
        print(f"✗ Error: {e}")
    finally:
        input("\nPress Enter to continue...")

def delete_expense():
    """Delete an expense."""
    try:
        print("\n--- Delete Expense ---")
        if not tracker.expenses:
            print("No expenses to delete.")
        else:
            print(f"{'#':<3} {'Description':<20} {'Category':<12} {'Amount':<10}")
            print("-" * 50)
            
            for idx, expense in enumerate(tracker.expenses):
                print(f"{idx:<3} {expense.description:<20} {expense.category:<12} ${float(expense.amount):>8.2f}")
            
            choice = input("\nEnter expense number to delete (or 'cancel'): ").strip()
            
            if choice.lower() == 'cancel':
                print("Cancelled.")
            else:
                idx = int(choice)
                if 0 <= idx < len(tracker.expenses):
                    tracker.delete_expense(tracker.expenses[idx])
                    print("✓ Expense deleted successfully!")
                else:
                    print("✗ Invalid selection.")
    except ValueError:
        print("✗ Invalid input.")
    finally:
        input("\nPress Enter to continue...")

def set_budget():
    """Set a budget."""
    try:
        print("\n--- Set Budget ---")
        budget = float(input("Enter monthly budget: $"))
        tracker.set_budget(budget)
        print(f"✓ Budget set to ${budget:.2f}")
    except ValueError:
        print("✗ Invalid amount. Please enter a number.")
    finally:
        input("\nPress Enter to continue...")

def check_budget():
    """Check budget status."""
    print("\n--- Budget Status ---")
    if tracker.budget is None:
        print("No budget set.")
    else:
        total = tracker.get_total_expenses()
        remaining = tracker.budget - total
        percentage = (total / tracker.budget * 100) if tracker.budget > 0 else 0
        
        print(f"Budget: ${tracker.budget:.2f}")
        print(f"Spent: ${total:.2f}")
        print(f"Remaining: ${remaining:.2f}")
        print(f"Usage: {percentage:.1f}%")
        
        if remaining < 0:
            print("⚠ You have exceeded your budget!")
        elif percentage >= 80:
            print("⚠ You are nearing your budget limit!")
    input("\nPress Enter to continue...")

def export_expenses():
    """Export expenses to CSV."""
    try:
        print("\n--- Export Expenses ---")
        file_path = input("Enter file path (default: expenses.csv): ").strip()
        if not file_path:
            file_path = "expenses.csv"
        
        tracker.export_expenses(file_path)
        print(f"✓ Expenses exported to {file_path}")
    except Exception as e:
        print(f"✗ Export failed: {e}")
    finally:
        input("\nPress Enter to continue...")

def display_menu():
    """Display main menu."""
    print("\n" + "=" * 40)
    print("    EXPENSE TRACKER")
    print("=" * 40)
    print("1. Add Expense")
    print("2. View All Expenses")
    print("3. View Summary")
    print("4. View by Category")
    print("5. Search Expenses")
    print("6. Delete Expense")
    print("7. Set Budget")
    print("8. Check Budget Status")
    print("9. Export Expenses")
    print("0. Exit")
    print("=" * 40)

def main():
    """Main application loop."""
    while True:
        display_menu()
        choice = input("Enter your choice (0-9): ").strip()
        
        if choice == '1':
            add_expense()
        elif choice == '2':
            view_all_expenses()
        elif choice == '3':
            view_summary()
        elif choice == '4':
            view_expenses_by_category()
        elif choice == '5':
            search_expenses()
        elif choice == '6':
            delete_expense()
        elif choice == '7':
            set_budget()
        elif choice == '8':
            check_budget()
        elif choice == '9':
            export_expenses()
        elif choice == '0':
            print("\nThank you for using Expense Tracker. Goodbye!")
            break
        else:
            print("✗ Invalid choice. Please try again.")
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    # Predefined list of expenses for testing
    from expense_tracker import Expense
    
    tracker.expenses = [
        Expense(15.50, 'Food', 'Lunch'),
        Expense(2.75, 'Transport', 'Bus Ticket'),
        Expense(45.30, 'Food', 'Groceries'),
        Expense(12.00, 'Entertainment', 'Movie Ticket'),
        Expense(30.00, 'Transport', 'Gas'),
    ]
    main()