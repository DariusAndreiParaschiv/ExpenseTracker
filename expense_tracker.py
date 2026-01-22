class Expense:
    def __init__(self, amount, category, description=""):
        self.amount = amount
        self.category = category
        self.date = None
        self.description = description
        
    def __repr__(self):
        return f"Expense(amount={self.amount}, category='{self.category}', date={self.date}, description='{self.description}')"
    
class ExpenseTracker:
    def __init__(self):
        self.expenses = []
        self.budget = None
        
    def add_expense(self, amount, category, description=""):
        expense = Expense(amount, category, description)
        self.expenses.append(expense)

    def set_budget(self, budget):
        self.budget = budget

    def search_expenses(self, keyword=None, amount=None, category=None, date=None):
        results = self.expenses
        
        if keyword:
            results = [expense for expense in results if keyword.lower() in expense.description.lower()]
        
        if amount is not None:
            results = [expense for expense in results if expense.amount == amount]
        
        if category:
            results = [expense for expense in results if expense.category == category]
        
        if date is not None:
            results = [expense for expense in results if expense.date == date]
        
        return results
    
    def filter_expenses(self, **filters):
        results = self.expenses
        for field, value in filters.items():
            results = [expense for expense in results if getattr(expense, field, None) == value]
        return results
        
    def get_expenses_by_category(self, category):
        return [expense for expense in self.expenses if expense.category == category]
    
    def delete_expense(self, expense):
        if expense in self.expenses:
            self.expenses.remove(expense)
    
    def get_total_expenses(self):
        return sum(expense.amount for expense in self.expenses)
    
    def export_expenses(self, file_path="expenses.csv"):
        import csv
        with open(file_path, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['amount', 'category', 'date', 'description'])
            for expense in self.expenses:
                writer.writerow([expense.amount, expense.category, expense.date, expense.description])
    
    def __repr__(self):
        return f"ExpenseTracker(expenses={self.expenses})"