import pytest
import csv
import os
import tempfile
from unittest.mock import patch, MagicMock, call
from expense_tracker import Expense, ExpenseTracker
import main


class TestExpense:
    """Test cases for the Expense class."""
    
    def test_expense_init_with_all_params(self):
        """Test Expense initialization with all parameters."""
        expense = Expense(50.00, "Food", "Lunch")
        assert expense.amount == 50.00
        assert expense.category == "Food"
        assert expense.description == "Lunch"
        assert expense.date is None
    
    def test_expense_init_with_default_description(self):
        """Test Expense initialization with default description."""
        expense = Expense(25.00, "Transport")
        assert expense.amount == 25.00
        assert expense.category == "Transport"
        assert expense.description == ""
        assert expense.date is None
    
    def test_expense_repr(self):
        """Test Expense string representation."""
        expense = Expense(100.00, "Entertainment", "Concert")
        repr_str = repr(expense)
        assert "Expense" in repr_str
        assert "100.0" in repr_str
        assert "Entertainment" in repr_str
        assert "Concert" in repr_str
    
    def test_expense_with_different_amounts(self):
        """Test Expense with various amount values."""
        amounts = [0.01, 10.50, 1000.99, 5.0]
        for amount in amounts:
            expense = Expense(amount, "Test")
            assert expense.amount == amount
    
    def test_expense_with_various_categories(self):
        """Test Expense with different category values."""
        categories = ["Food", "Transport", "Entertainment", "Utilities", "Health"]
        for category in categories:
            expense = Expense(10.00, category)
            assert expense.category == category


class TestExpenseTracker:
    """Test cases for the ExpenseTracker class."""
    
    @pytest.fixture
    def tracker(self):
        """Create a fresh ExpenseTracker instance for each test."""
        return ExpenseTracker()
    
    # Test initialization
    def test_tracker_init(self, tracker):
        """Test ExpenseTracker initialization."""
        assert tracker.expenses == []
        assert tracker.budget is None
    
    # Test add_expense method
    def test_add_expense_single(self, tracker):
        """Test adding a single expense."""
        tracker.add_expense(50.00, "Food", "Lunch")
        assert len(tracker.expenses) == 1
        assert tracker.expenses[0].amount == 50.00
        assert tracker.expenses[0].category == "Food"
        assert tracker.expenses[0].description == "Lunch"
    
    def test_add_expense_multiple(self, tracker):
        """Test adding multiple expenses."""
        tracker.add_expense(50.00, "Food", "Lunch")
        tracker.add_expense(25.00, "Transport", "Bus")
        tracker.add_expense(100.00, "Entertainment", "Movie")
        
        assert len(tracker.expenses) == 3
        assert tracker.expenses[1].category == "Transport"
        assert tracker.expenses[2].amount == 100.00
    
    def test_add_expense_without_description(self, tracker):
        """Test adding an expense without description."""
        tracker.add_expense(30.00, "Utilities")
        assert len(tracker.expenses) == 1
        assert tracker.expenses[0].description == ""
    
    def test_add_expense_with_zero_amount(self, tracker):
        """Test adding an expense with zero amount."""
        tracker.add_expense(0.00, "Test", "Zero expense")
        assert len(tracker.expenses) == 1
        assert tracker.expenses[0].amount == 0.00
    
    def test_add_expense_with_negative_amount(self, tracker):
        """Test adding an expense with negative amount."""
        tracker.add_expense(-50.00, "Refund", "Money back")
        assert len(tracker.expenses) == 1
        assert tracker.expenses[0].amount == -50.00
    
    # Test set_budget method
    def test_set_budget(self, tracker):
        """Test setting a budget."""
        tracker.set_budget(1000.00)
        assert tracker.budget == 1000.00
    
    def test_set_budget_update(self, tracker):
        """Test updating an existing budget."""
        tracker.set_budget(500.00)
        assert tracker.budget == 500.00
        
        tracker.set_budget(1500.00)
        assert tracker.budget == 1500.00
    
    def test_set_budget_zero(self, tracker):
        """Test setting budget to zero."""
        tracker.set_budget(0.00)
        assert tracker.budget == 0.00
    
    def test_set_budget_negative(self, tracker):
        """Test setting negative budget."""
        tracker.set_budget(-100.00)
        assert tracker.budget == -100.00
    
    # Test get_total_expenses method
    def test_get_total_expenses_empty(self, tracker):
        """Test total expenses when no expenses exist."""
        assert tracker.get_total_expenses() == 0
    
    def test_get_total_expenses_single(self, tracker):
        """Test total expenses with a single expense."""
        tracker.add_expense(50.00, "Food")
        assert tracker.get_total_expenses() == 50.00
    
    def test_get_total_expenses_multiple(self, tracker):
        """Test total expenses with multiple expenses."""
        tracker.add_expense(50.00, "Food")
        tracker.add_expense(25.00, "Transport")
        tracker.add_expense(100.00, "Entertainment")
        
        assert tracker.get_total_expenses() == 175.00
    
    def test_get_total_expenses_with_negative(self, tracker):
        """Test total expenses with negative values."""
        tracker.add_expense(100.00, "Expense")
        tracker.add_expense(-20.00, "Refund")
        
        assert tracker.get_total_expenses() == 80.00
    
    def test_get_total_expenses_decimal_precision(self, tracker):
        """Test total expenses with decimal values."""
        tracker.add_expense(10.50, "Food")
        tracker.add_expense(25.75, "Transport")
        tracker.add_expense(15.25, "Entertainment")
        
        assert tracker.get_total_expenses() == pytest.approx(51.50)
    
    # Test search_expenses method
    def test_search_expenses_by_keyword(self, tracker):
        """Test searching expenses by keyword."""
        tracker.add_expense(50.00, "Food", "Lunch at restaurant")
        tracker.add_expense(25.00, "Transport", "Bus ticket")
        tracker.add_expense(100.00, "Food", "Grocery shopping")
        
        results = tracker.search_expenses(keyword="lunch")
        assert len(results) == 1
        assert results[0].description == "Lunch at restaurant"
    
    def test_search_expenses_by_keyword_case_insensitive(self, tracker):
        """Test keyword search is case insensitive."""
        tracker.add_expense(50.00, "Food", "LUNCH")
        tracker.add_expense(25.00, "Transport", "Bus ticket")
        
        results = tracker.search_expenses(keyword="lunch")
        assert len(results) == 1
    
    def test_search_expenses_by_amount(self, tracker):
        """Test searching expenses by amount."""
        tracker.add_expense(50.00, "Food")
        tracker.add_expense(50.00, "Transport")
        tracker.add_expense(75.00, "Entertainment")
        
        results = tracker.search_expenses(amount=50.00)
        assert len(results) == 2
    
    def test_search_expenses_by_category(self, tracker):
        """Test searching expenses by category."""
        tracker.add_expense(50.00, "Food", "Lunch")
        tracker.add_expense(25.00, "Transport", "Bus")
        tracker.add_expense(100.00, "Food", "Groceries")
        
        results = tracker.search_expenses(category="Food")
        assert len(results) == 2
        assert all(exp.category == "Food" for exp in results)
    
    def test_search_expenses_by_date(self, tracker):
        """Test searching expenses by date."""
        tracker.add_expense(50.00, "Food", "Lunch")
        tracker.expenses[0].date = "2024-01-15"
        
        tracker.add_expense(25.00, "Transport", "Bus")
        tracker.expenses[1].date = "2024-01-16"
        
        results = tracker.search_expenses(date="2024-01-15")
        assert len(results) == 1
        assert results[0].date == "2024-01-15"
    
    def test_search_expenses_multiple_criteria(self, tracker):
        """Test searching with multiple criteria."""
        tracker.add_expense(50.00, "Food", "Lunch")
        tracker.add_expense(50.00, "Transport", "Bus")
        tracker.add_expense(100.00, "Food", "Lunch")
        
        results = tracker.search_expenses(category="Food", amount=50.00)
        assert len(results) == 1
    
    def test_search_expenses_no_results(self, tracker):
        """Test search with no matching results."""
        tracker.add_expense(50.00, "Food", "Lunch")
        
        results = tracker.search_expenses(keyword="nonexistent")
        assert len(results) == 0
    
    def test_search_expenses_no_filters(self, tracker):
        """Test search with no filters returns all expenses."""
        tracker.add_expense(50.00, "Food")
        tracker.add_expense(25.00, "Transport")
        
        results = tracker.search_expenses()
        assert len(results) == 2
    
    # Test filter_expenses method
    def test_filter_expenses_by_category(self, tracker):
        """Test filtering expenses by category."""
        tracker.add_expense(50.00, "Food")
        tracker.add_expense(25.00, "Transport")
        tracker.add_expense(100.00, "Food")
        
        results = tracker.filter_expenses(category="Food")
        assert len(results) == 2
    
    def test_filter_expenses_by_amount(self, tracker):
        """Test filtering expenses by amount."""
        tracker.add_expense(50.00, "Food")
        tracker.add_expense(50.00, "Transport")
        tracker.add_expense(75.00, "Entertainment")
        
        results = tracker.filter_expenses(amount=50.00)
        assert len(results) == 2
    
    def test_filter_expenses_by_multiple_attributes(self, tracker):
        """Test filtering by multiple attributes."""
        tracker.add_expense(50.00, "Food", "Lunch")
        tracker.add_expense(50.00, "Food", "Dinner")
        tracker.add_expense(25.00, "Transport")
        
        results = tracker.filter_expenses(category="Food", amount=50.00)
        assert len(results) == 2
    
    def test_filter_expenses_no_matches(self, tracker):
        """Test filter with no matching results."""
        tracker.add_expense(50.00, "Food")
        
        results = tracker.filter_expenses(category="NonExistent")
        assert len(results) == 0
    
    def test_filter_expenses_empty_tracker(self, tracker):
        """Test filter on empty tracker."""
        results = tracker.filter_expenses(category="Food")
        assert len(results) == 0
    
    # Test get_expenses_by_category method
    def test_get_expenses_by_category(self, tracker):
        """Test getting expenses by category."""
        tracker.add_expense(50.00, "Food", "Lunch")
        tracker.add_expense(25.00, "Transport", "Bus")
        tracker.add_expense(100.00, "Food", "Groceries")
        
        results = tracker.get_expenses_by_category("Food")
        assert len(results) == 2
        assert all(exp.category == "Food" for exp in results)
    
    def test_get_expenses_by_category_no_results(self, tracker):
        """Test getting expenses from non-existent category."""
        tracker.add_expense(50.00, "Food")
        
        results = tracker.get_expenses_by_category("Transport")
        assert len(results) == 0
    
    def test_get_expenses_by_category_empty_tracker(self, tracker):
        """Test getting expenses from empty tracker."""
        results = tracker.get_expenses_by_category("Food")
        assert len(results) == 0
    
    def test_get_expenses_by_category_case_sensitive(self, tracker):
        """Test that category search is case sensitive."""
        tracker.add_expense(50.00, "Food")
        
        results = tracker.get_expenses_by_category("food")
        assert len(results) == 0
    
    # Test delete_expense method
    def test_delete_expense(self, tracker):
        """Test deleting an expense."""
        expense = Expense(50.00, "Food", "Lunch")
        tracker.add_expense(50.00, "Food", "Lunch")
        
        assert len(tracker.expenses) == 1
        tracker.delete_expense(tracker.expenses[0])
        assert len(tracker.expenses) == 0
    
    def test_delete_expense_from_multiple(self, tracker):
        """Test deleting one expense from multiple."""
        tracker.add_expense(50.00, "Food", "Lunch")
        tracker.add_expense(25.00, "Transport", "Bus")
        tracker.add_expense(100.00, "Entertainment", "Movie")
        
        tracker.delete_expense(tracker.expenses[1])
        assert len(tracker.expenses) == 2
        assert tracker.expenses[1].category == "Entertainment"
    
    def test_delete_expense_not_in_list(self, tracker):
        """Test deleting an expense not in the tracker."""
        tracker.add_expense(50.00, "Food")
        external_expense = Expense(25.00, "Transport")
        
        tracker.delete_expense(external_expense)
        assert len(tracker.expenses) == 1
    
    def test_delete_expense_from_empty_tracker(self, tracker):
        """Test deleting from empty tracker."""
        expense = Expense(50.00, "Food")
        tracker.delete_expense(expense)
        assert len(tracker.expenses) == 0
    
    # Test export_expenses method
    def test_export_expenses_to_csv(self, tracker):
        """Test exporting expenses to CSV file."""
        tracker.add_expense(50.00, "Food", "Lunch")
        tracker.add_expense(25.00, "Transport", "Bus")
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as temp_file:
            temp_path = temp_file.name
        
        try:
            tracker.export_expenses(temp_path)
            
            with open(temp_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                rows = list(reader)
            
            assert len(rows) == 3  # header + 2 expenses
            assert rows[0] == ['amount', 'category', 'date', 'description']
            assert rows[1][0] == '50.0'
            assert rows[1][1] == 'Food'
            assert rows[2][0] == '25.0'
            assert rows[2][1] == 'Transport'
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_export_expenses_empty_tracker(self, tracker):
        """Test exporting empty tracker to CSV."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as temp_file:
            temp_path = temp_file.name
        
        try:
            tracker.export_expenses(temp_path)
            
            with open(temp_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                rows = list(reader)
            
            assert len(rows) == 1  # only header
            assert rows[0] == ['amount', 'category', 'date', 'description']
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_export_expenses_with_special_characters(self, tracker):
        """Test exporting expenses with special characters."""
        tracker.add_expense(50.00, "Food", "Lunch at café, 'special' place")
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as temp_file:
            temp_path = temp_file.name
        
        try:
            tracker.export_expenses(temp_path)
            
            with open(temp_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                rows = list(reader)
            
            assert "café" in rows[1][3]
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_export_expenses_with_date(self, tracker):
        """Test exporting expenses with date information."""
        tracker.add_expense(50.00, "Food", "Lunch")
        tracker.expenses[0].date = "2024-01-15"
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as temp_file:
            temp_path = temp_file.name
        
        try:
            tracker.export_expenses(temp_path)
            
            with open(temp_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                rows = list(reader)
            
            assert rows[1][2] == "2024-01-15"
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_export_expenses_default_filename(self, tracker):
        """Test exporting with default filename."""
        tracker.add_expense(50.00, "Food")
        
        default_file = "expenses.csv"
        try:
            tracker.export_expenses(default_file)
            assert os.path.exists(default_file)
        finally:
            if os.path.exists(default_file):
                os.remove(default_file)
    
    # Test __repr__ method
    def test_tracker_repr(self, tracker):
        """Test ExpenseTracker string representation."""
        tracker.add_expense(50.00, "Food")
        repr_str = repr(tracker)
        assert "ExpenseTracker" in repr_str


class TestIntegration:
    """Integration tests for Expense and ExpenseTracker."""
    
    def test_complete_workflow(self):
        """Test a complete workflow with tracker."""
        tracker = ExpenseTracker()
        
        # Add expenses
        tracker.add_expense(50.00, "Food", "Lunch")
        tracker.add_expense(25.00, "Transport", "Bus")
        tracker.add_expense(100.00, "Food", "Groceries")
        
        # Set budget
        tracker.set_budget(200.00)
        
        # Check totals
        assert tracker.get_total_expenses() == 175.00
        
        # Filter and search
        food_expenses = tracker.get_expenses_by_category("Food")
        assert len(food_expenses) == 2
        
        # Delete an expense
        tracker.delete_expense(tracker.expenses[0])
        assert tracker.get_total_expenses() == 125.00
    
    def test_multiple_operations(self):
        """Test multiple operations on tracker."""
        tracker = ExpenseTracker()
        
        # Add various expenses
        expenses_data = [
            (10.50, "Food", "Coffee"),
            (45.00, "Transport", "Gas"),
            (20.00, "Entertainment", "Concert ticket"),
            (30.00, "Food", "Dinner"),
            (15.00, "Utilities", "Electric bill"),
        ]
        
        for amount, category, description in expenses_data:
            tracker.add_expense(amount, category, description)
        
        # Test searches
        food_results = tracker.search_expenses(category="Food")
        assert len(food_results) == 2
        
        # Test filters
        high_value = tracker.filter_expenses(amount=45.00)
        assert len(high_value) == 1
        
        # Test total
        total = tracker.get_total_expenses()
        assert total == pytest.approx(120.50)


class TestUIFunctions:
    """Test cases for UI-related functions in main.py."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Reset tracker before each test."""
        main.tracker.expenses = []
        main.tracker.budget = None
        yield
        main.tracker.expenses = []
        main.tracker.budget = None
    
    # Test add_expense function
    @patch('builtins.input', side_effect=['50.00', 'Food', 'Lunch', ''])
    @patch('builtins.print')
    def test_add_expense_success(self, mock_print, mock_input):
        """Test adding an expense successfully."""
        main.add_expense()
        
        assert len(main.tracker.expenses) == 1
        assert main.tracker.expenses[0].amount == 50.00
        assert main.tracker.expenses[0].category == "Food"
        assert main.tracker.expenses[0].description == "Lunch"
        mock_print.assert_any_call("✓ Expense added successfully!")
    
    @patch('builtins.input', side_effect=['invalid', ''])
    @patch('builtins.print')
    def test_add_expense_invalid_amount(self, mock_print, mock_input):
        """Test adding an expense with invalid amount."""
        main.add_expense()
        
        assert len(main.tracker.expenses) == 0
        mock_print.assert_any_call("✗ Invalid amount. Please enter a number.")
    
    @patch('builtins.input', side_effect=['75.50', 'Transport', '', ''])
    @patch('builtins.print')
    def test_add_expense_without_description(self, mock_print, mock_input):
        """Test adding an expense without description."""
        main.add_expense()
        
        assert len(main.tracker.expenses) == 1
        assert main.tracker.expenses[0].description == ""
    
    # Test view_all_expenses function
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_view_all_expenses_empty(self, mock_print, mock_input):
        """Test viewing expenses when tracker is empty."""
        main.view_all_expenses()
        
        mock_print.assert_any_call("No expenses recorded.")
    
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_view_all_expenses_with_data(self, mock_print, mock_input):
        """Test viewing all expenses with data."""
        main.tracker.add_expense(50.00, "Food", "Lunch")
        main.tracker.add_expense(25.00, "Transport", "Bus")
        
        main.view_all_expenses()
        
        # Check that expenses were printed
        printed_texts = [str(call_args) for call_args in mock_print.call_args_list]
        output = ''.join([str(call_args) for call_args in mock_print.call_args_list])
        assert "Lunch" in output or any("Lunch" in str(arg) for arg in mock_print.call_args_list)
    
    # Test view_summary function
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_view_summary_empty(self, mock_print, mock_input):
        """Test view summary when no expenses exist."""
        main.view_summary()
        
        mock_print.assert_any_call("No expenses recorded.")
    
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_view_summary_with_expenses(self, mock_print, mock_input):
        """Test view summary with expenses."""
        main.tracker.add_expense(50.00, "Food")
        main.tracker.add_expense(25.00, "Transport")
        
        main.view_summary()
        
        # Verify the total was calculated and printed
        output = str(mock_print.call_args_list)
        assert "75" in output or "Total Expenses" in output
    
    # Test view_expenses_by_category function
    @patch('builtins.input', side_effect=['Food', ''])
    @patch('builtins.print')
    def test_view_expenses_by_category_found(self, mock_print, mock_input):
        """Test viewing expenses for a specific category."""
        main.tracker.add_expense(50.00, "Food", "Lunch")
        main.tracker.add_expense(25.00, "Transport", "Bus")
        main.tracker.add_expense(100.00, "Food", "Groceries")
        
        main.view_expenses_by_category()
        
        output = str(mock_print.call_args_list)
        assert "Food" in output
    
    @patch('builtins.input', side_effect=['NonExistent', ''])
    @patch('builtins.print')
    def test_view_expenses_by_category_not_found(self, mock_print, mock_input):
        """Test viewing expenses for non-existent category."""
        main.tracker.add_expense(50.00, "Food")
        
        main.view_expenses_by_category()
        
        mock_print.assert_any_call("No expenses found in 'NonExistent' category.")
    
    # Test search_expenses function
    @patch('builtins.input', side_effect=['1', 'lunch', ''])
    @patch('builtins.print')
    def test_search_expenses_by_keyword(self, mock_print, mock_input):
        """Test searching expenses by keyword."""
        main.tracker.add_expense(50.00, "Food", "Lunch at restaurant")
        main.tracker.add_expense(25.00, "Transport", "Bus ticket")
        
        main.search_expenses()
        
        output = str(mock_print.call_args_list)
        assert "Found" in output or "Lunch" in output
    
    @patch('builtins.input', side_effect=['2', '50.00', ''])
    @patch('builtins.print')
    def test_search_expenses_by_amount(self, mock_print, mock_input):
        """Test searching expenses by amount."""
        main.tracker.add_expense(50.00, "Food")
        main.tracker.add_expense(50.00, "Transport")
        main.tracker.add_expense(75.00, "Entertainment")
        
        main.search_expenses()
        
        output = str(mock_print.call_args_list)
        assert "Found" in output or "expense" in output.lower()
    
    @patch('builtins.input', side_effect=['3', 'Food', ''])
    @patch('builtins.print')
    def test_search_expenses_by_category(self, mock_print, mock_input):
        """Test searching expenses by category."""
        main.tracker.add_expense(50.00, "Food", "Lunch")
        main.tracker.add_expense(25.00, "Transport", "Bus")
        
        main.search_expenses()
        
        output = str(mock_print.call_args_list)
        assert "Found" in output or "Food" in output
    
    @patch('builtins.input', side_effect=['4', ''])
    @patch('builtins.print')
    def test_search_expenses_all(self, mock_print, mock_input):
        """Test viewing all expenses via search."""
        main.tracker.add_expense(50.00, "Food")
        main.tracker.add_expense(25.00, "Transport")
        
        main.search_expenses()
        
        output = str(mock_print.call_args_list)
        assert "Found" in output or "expense" in output.lower()
    
    @patch('builtins.input', side_effect=['5', ''])
    @patch('builtins.print')
    def test_search_expenses_invalid_choice(self, mock_print, mock_input):
        """Test search with invalid choice."""
        main.search_expenses()
        
        mock_print.assert_any_call("✗ Invalid choice.")
    
    @patch('builtins.input', side_effect=['1', 'nonexistent', ''])
    @patch('builtins.print')
    def test_search_expenses_no_results(self, mock_print, mock_input):
        """Test search with no results."""
        main.tracker.add_expense(50.00, "Food", "Lunch")
        
        main.search_expenses()
        
        mock_print.assert_any_call("No expenses found.")
    
    # Test delete_expense function
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_delete_expense_empty_tracker(self, mock_print, mock_input):
        """Test deleting from empty tracker."""
        main.delete_expense()
        
        mock_print.assert_any_call("No expenses to delete.")
    
    @patch('builtins.input', side_effect=['0', ''])
    @patch('builtins.print')
    def test_delete_expense_success(self, mock_print, mock_input):
        """Test deleting an expense successfully."""
        main.tracker.add_expense(50.00, "Food", "Lunch")
        main.tracker.add_expense(25.00, "Transport", "Bus")
        
        main.delete_expense()
        
        assert len(main.tracker.expenses) == 1
        mock_print.assert_any_call("✓ Expense deleted successfully!")
    
    @patch('builtins.input', side_effect=['cancel', ''])
    @patch('builtins.print')
    def test_delete_expense_cancel(self, mock_print, mock_input):
        """Test cancelling expense deletion."""
        main.tracker.add_expense(50.00, "Food")
        
        main.delete_expense()
        
        assert len(main.tracker.expenses) == 1
        mock_print.assert_any_call("Cancelled.")
    
    @patch('builtins.input', side_effect=['99', ''])
    @patch('builtins.print')
    def test_delete_expense_invalid_index(self, mock_print, mock_input):
        """Test deleting with invalid index."""
        main.tracker.add_expense(50.00, "Food")
        
        main.delete_expense()
        
        assert len(main.tracker.expenses) == 1
        mock_print.assert_any_call("✗ Invalid selection.")
    
    @patch('builtins.input', side_effect=['invalid', ''])
    @patch('builtins.print')
    def test_delete_expense_invalid_input(self, mock_print, mock_input):
        """Test delete with invalid input."""
        main.tracker.add_expense(50.00, "Food")
        
        main.delete_expense()
        
        mock_print.assert_any_call("✗ Invalid input.")
    
    # Test set_budget function
    @patch('builtins.input', side_effect=['1000.00', ''])
    @patch('builtins.print')
    def test_set_budget_success(self, mock_print, mock_input):
        """Test setting a budget successfully."""
        main.set_budget()
        
        assert main.tracker.budget == 1000.00
        mock_print.assert_any_call("✓ Budget set to $1000.00")
    
    @patch('builtins.input', side_effect=['invalid', ''])
    @patch('builtins.print')
    def test_set_budget_invalid_amount(self, mock_print, mock_input):
        """Test setting budget with invalid amount."""
        main.set_budget()
        
        assert main.tracker.budget is None
        mock_print.assert_any_call("✗ Invalid amount. Please enter a number.")
    
    # Test check_budget function
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_check_budget_no_budget_set(self, mock_print, mock_input):
        """Test check budget when no budget is set."""
        main.check_budget()
        
        mock_print.assert_any_call("No budget set.")
    
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_check_budget_within_limit(self, mock_print, mock_input):
        """Test check budget when within limit."""
        main.tracker.set_budget(200.00)
        main.tracker.add_expense(50.00, "Food")
        main.tracker.add_expense(50.00, "Transport")
        
        main.check_budget()
        
        output = str(mock_print.call_args_list)
        assert "Budget" in output or "Spent" in output
    
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_check_budget_exceeded(self, mock_print, mock_input):
        """Test check budget when exceeded."""
        main.tracker.set_budget(100.00)
        main.tracker.add_expense(150.00, "Food")
        
        main.check_budget()
        
        mock_print.assert_any_call("⚠ You have exceeded your budget!")
    
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_check_budget_nearing_limit(self, mock_print, mock_input):
        """Test check budget when nearing limit."""
        main.tracker.set_budget(100.00)
        main.tracker.add_expense(85.00, "Food")
        
        main.check_budget()
        
        mock_print.assert_any_call("⚠ You are nearing your budget limit!")
    
    # Test export_expenses function
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_export_expenses_default(self, mock_print, mock_input):
        """Test exporting expenses with default filename."""
        main.tracker.add_expense(50.00, "Food")
        
        try:
            main.export_expenses()
            
            assert os.path.exists("expenses.csv")
            mock_print.assert_any_call("✓ Expenses exported to expenses.csv")
        finally:
            if os.path.exists("expenses.csv"):
                os.remove("expenses.csv")
    
    @patch('builtins.input', return_value='test_export.csv')
    @patch('builtins.print')
    def test_export_expenses_custom_filename(self, mock_print, mock_input):
        """Test exporting expenses with custom filename."""
        main.tracker.add_expense(50.00, "Food")
        
        try:
            main.export_expenses()
            
            assert os.path.exists("test_export.csv")
            mock_print.assert_any_call("✓ Expenses exported to test_export.csv")
        finally:
            if os.path.exists("test_export.csv"):
                os.remove("test_export.csv")
    
    # Test display_menu function
    @patch('builtins.print')
    def test_display_menu(self, mock_print):
        """Test menu display."""
        main.display_menu()
        
        output = str(mock_print.call_args_list)
        assert "EXPENSE TRACKER" in output
        assert "Add Expense" in output
        assert "Exit" in output
    
    # Test main function
    @patch('builtins.input', side_effect=['0'])
    @patch('builtins.print')
    def test_main_exit(self, mock_print, mock_input):
        """Test main function with exit."""
        main.main()
        
        mock_print.assert_any_call("\nThank you for using Expense Tracker. Goodbye!")
    
    @patch('builtins.input', side_effect=['1', '50.00', 'Food', 'Lunch', '', '0'])
    @patch('builtins.print')
    def test_main_add_and_exit(self, mock_print, mock_input):
        """Test main function adding expense and exiting."""
        main.main()
        
        assert len(main.tracker.expenses) == 1
        mock_print.assert_any_call("✓ Expense added successfully!")
    
    @patch('builtins.input', side_effect=['2', '', '0'])
    @patch('builtins.print')
    def test_main_view_and_exit(self, mock_print, mock_input):
        """Test main function viewing expenses and exiting."""
        main.tracker.add_expense(50.00, "Food")
        
        main.main()
        
        mock_print.assert_any_call("\n--- All Expenses ---")
    
    @patch('builtins.input', side_effect=['invalid', '', '0'])
    @patch('builtins.print')
    def test_main_invalid_choice(self, mock_print, mock_input):
        """Test main function with invalid choice."""
        main.main()
        
        mock_print.assert_any_call("✗ Invalid choice. Please try again.")
