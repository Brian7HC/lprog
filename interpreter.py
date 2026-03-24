class BudgetLangInterpreter:
    def __init__(self):
        self.total_income = 0.0
        self.total_expenses = 0.0
        self.income_sources = {}
        self.expense_categories = {}
        self.limits = {}
        self.goal = None

    def run_line(self, line):
        line = line.strip()

        if not line:
            return

        if line.startswith("#"):
            return

        tokens = self.tokenize(line)
        command = tokens[0].lower()

        if command == "income":
            self.handle_income(tokens)

        elif command == "expense":
            self.handle_expense(tokens)

        elif command == "limit":
            self.handle_limit(tokens)

        elif command == "goal":
            self.handle_goal(tokens)

        elif command == "show":
            self.handle_show(tokens)

        elif command == "check":
            self.handle_check(tokens)

        elif command == "summary":
            self.handle_summary(tokens)

        elif command == "print":
            self.handle_print(line)

        elif command == "reset":
            self.handle_reset(tokens)

        elif command == "help":
            self.handle_help(tokens)

        else:
            print(f"Error: Unknown command '{command}'")

    def tokenize(self, line):
        if '"' in line:
            first_quote = line.find('"')
            last_quote = line.rfind('"')

            if first_quote == last_quote:
                raise ValueError("Unterminated string")

            before = line[:first_quote].split()
            string_part = line[first_quote:last_quote + 1]
            after = line[last_quote + 1:].split()

            return before + [string_part] + after

        return line.split()

    def handle_income(self, tokens):
        if len(tokens) != 3:
            print("Usage: income <source> <amount>")
            return

        source = tokens[1]
        try:
            amount = float(tokens[2])
        except ValueError:
            print("Error: amount must be a number")
            return

        if amount <= 0:
            print("Error: amount must be positive")
            return

        self.total_income += amount
        self.income_sources[source] = self.income_sources.get(source, 0) + amount

        print(f"Income recorded: {source} = ${amount:.2f}")

    def handle_expense(self, tokens):
        if len(tokens) != 3:
            print("Usage: expense <category> <amount>")
            return

        category = tokens[1]
        try:
            amount = float(tokens[2])
        except ValueError:
            print("Error: amount must be a number")
            return

        if amount <= 0:
            print("Error: amount must be positive")
            return

        self.total_expenses += amount
        self.expense_categories[category] = self.expense_categories.get(category, 0) + amount

        print(f"Expense recorded: {category} = ${amount:.2f}")

    def handle_limit(self, tokens):
        if len(tokens) != 3:
            print("Usage: limit <category> <amount>")
            return

        category = tokens[1]
        try:
            amount = float(tokens[2])
        except ValueError:
            print("Error: limit must be a number")
            return

        if amount <= 0:
            print("Error: limit must be positive")
            return

        self.limits[category] = amount
        print(f"Limit set: {category} = ${amount:.2f}")

    def handle_goal(self, tokens):
        if len(tokens) != 2:
            print("Usage: goal <amount>")
            return

        try:
            amount = float(tokens[1])
        except ValueError:
            print("Error: goal must be a number")
            return

        if amount <= 0:
            print("Error: goal must be positive")
            return

        self.goal = amount
        print(f"Savings goal set: ${amount:.2f}")

    def handle_show(self, tokens):
        if len(tokens) < 2:
            print("Usage: show balance | show income | show expenses | show category <name>")
            return

        target = tokens[1].lower()

        if target == "balance":
            if len(tokens) != 2:
                print("Usage: show balance")
                return
            balance = self.total_income - self.total_expenses
            print(f"Balance: ${balance:.2f}")

        elif target == "income":
            if len(tokens) != 2:
                print("Usage: show income")
                return
            print(f"Total Income: ${self.total_income:.2f}")

        elif target == "expenses":
            if len(tokens) != 2:
                print("Usage: show expenses")
                return
            print(f"Total Expenses: ${self.total_expenses:.2f}")

        elif target == "category":
            if len(tokens) != 3:
                print("Usage: show category <name>")
                return

            name = tokens[2]
            if name in self.expense_categories:
                amount = self.expense_categories[name]
                print(f"{name}: ${amount:.2f}")
            else:
                print(f"Error: category '{name}' not found")

        else:
            print(f"Error: unknown show target '{target}'")

    def handle_check(self, tokens):
        if len(tokens) != 2:
            print("Usage: check goal | check limits")
            return

        target = tokens[1].lower()

        if target == "goal":
            if self.goal is None:
                print("Error: no goal has been set")
                return

            balance = self.total_income - self.total_expenses
            if balance >= self.goal:
                print(f"Goal reached. Balance = ${balance:.2f}, Goal = ${self.goal:.2f}")
            else:
                needed = self.goal - balance
                print(f"Goal not reached. Need ${needed:.2f} more")

        elif target == "limits":
            if not self.limits:
                print("Error: no limits have been set")
                return

            for category, limit in self.limits.items():
                spent = self.expense_categories.get(category, 0)
                if spent > limit:
                    print(f"{category}: OVER budget by ${spent - limit:.2f}")
                else:
                    print(f"{category}: within limit (${limit - spent:.2f} remaining)")

        else:
            print(f"Error: unknown check target '{target}'")

    def handle_summary(self, tokens):
        if len(tokens) != 1:
            print("Usage: summary")
            return

        balance = self.total_income - self.total_expenses

        print("\n===== BUDGET SUMMARY =====")
        print(f"Total Income:   ${self.total_income:.2f}")
        print(f"Total Expenses: ${self.total_expenses:.2f}")
        print(f"Balance:        ${balance:.2f}")

        if self.goal is not None:
            print(f"Goal:           ${self.goal:.2f}")

        print("\nIncome Sources:")
        if self.income_sources:
            for source, amount in self.income_sources.items():
                print(f"  {source}: ${amount:.2f}")
        else:
            print("  None")

        print("\nExpense Categories:")
        if self.expense_categories:
            for category, amount in self.expense_categories.items():
                print(f"  {category}: ${amount:.2f}")
        else:
            print("  None")

        print("==========================\n")

    def handle_print(self, line):
        first_quote = line.find('"')
        last_quote = line.rfind('"')

        if first_quote == -1 or last_quote == -1 or first_quote == last_quote:
            print('Usage: print "message"')
            return

        message = line[first_quote + 1:last_quote]
        print(message)

    def handle_reset(self, tokens):
        if len(tokens) != 1:
            print("Usage: reset")
            return

        self.total_income = 0.0
        self.total_expenses = 0.0
        self.income_sources = {}
        self.expense_categories = {}
        self.limits = {}
        self.goal = None

        print("All budget data has been reset.")

    def handle_help(self, tokens):
        if len(tokens) != 1:
            print("Usage: help")
            return

        print("""
Available BudgetLang commands:
  income <source> <amount>
  expense <category> <amount>
  limit <category> <amount>
  goal <amount>
  show balance
  show income
  show expenses
  show category <name>
  check goal
  check limits
  summary
  print "message"
  reset
  help
  exit
""")


def repl():
    interpreter = BudgetLangInterpreter()

    print("======================================")
    print("         BudgetLang Interpreter       ")
    print("======================================")
    print("Type 'help' for commands.")
    print("Type 'exit' to quit.\n")

    while True:
        try:
            line = input("BudgetLang > ").strip()
            if line.lower() == "exit":
                print("Goodbye.")
                break
            interpreter.run_line(line)
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    repl()


