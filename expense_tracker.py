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
        
    def add_expense(self, amount, category, description=""):
        expense = Expense(amount, category, description)
        self.expenses.append(expense)
        
    def get_expenses_by_category(self, category):
        return [expense for expense in self.expenses if expense.category == category]
    
    def delete_expense(self, expense):
        if expense in self.expenses:
            self.expenses.remove(expense)
    
    def get_total_expenses(self):
        return sum(expense.amount for expense in self.expenses)
    
    def __repr__(self):
        return f"ExpenseTracker(expenses={self.expenses})"