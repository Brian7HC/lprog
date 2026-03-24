# ================================================================
#
#   BUDGETLANG v1.0
#   A Tiny Domain-Specific Programming Language
#   for Personal Finance Tracking and Budget Management
#
#   Architecture: SOURCE CODE → LEXER → PARSER → INTERPRETER
#
#   Created for: Computer Science Assessment
#
#   Real-World Relevance:
#     Inspired by modern fintech applications, digital banking,
#     mobile budgeting tools, and smart finance dashboards.
#
#   Features:
#     1. Record income by source
#     2. Record expenses by category
#     3. Calculate and display balance
#     4. Set and check savings goals
#     5. Set and check category budget limits
#     6. Display category breakdowns
#     7. Generate full financial summary reports
#     8. Print custom messages
#     9. Error handling with helpful messages
#    10. File execution and interactive REPL
#
# ================================================================


# ================================================================
#  STAGE 1: LEXER (Lexical Analysis / Tokenizer)
# ================================================================
class Lexer:
    """
    The Lexer is the FIRST stage of the interpreter pipeline.

    Its job is to take a raw line of text (a string) and break
    it into a list of meaningful pieces called TOKENS.

    A token is the smallest meaningful unit in a language.
    For example:
        "income salary 3000"
    becomes:
        [('KEYWORD', 'income'), ('IDENTIFIER', 'salary'), ('NUMBER', 3000)]

    Token Types in BudgetLang:
        KEYWORD    — reserved words like income, expense, show
        NUMBER     — numeric values like 3000, 49.99
        IDENTIFIER — user-defined names like salary, food, rent
        STRING     — text in quotes like "hello world"

    Why do we need a Lexer?
        Raw text is hard for a program to understand directly.
        Tokens give structure so the Parser can work with
        clean, classified pieces of data.
    """

    # All reserved words in BudgetLang
    # These words have special meaning and cannot be used
    # as category names or source names
    KEYWORDS = {
        'income', 'expense', 'limit', 'goal',
        'show', 'check', 'summary', 'print',
        'balance', 'expenses', 'category',
        'limits', 'reset', 'help'
    }

    def tokenize(self, line):
        line = line.strip()
        tokens = []

        if '"' in line:
            parts = line.split('"')
            if len(parts) != 3:
                raise SyntaxError(
                    'Invalid string syntax. Use: print "your message"'
                )

            before_quote = parts[0].strip()
            string_content = parts[1]
            after_quote = parts[2].strip()

            if after_quote:
                raise SyntaxError(
                    'Unexpected text after string. Use: print "your message"'
                )

            for word in before_quote.split():
                tokens.append(self._classify_word(word))

            tokens.append(('STRING', string_content))
            return tokens

        # ── Handle normal commands (no quotes) ──
        words = line.split()
        for word in words:
            tokens.append(self._classify_word(word))

        return tokens

    def _classify_word(self, word):
        word_lower = word.lower()

        if word_lower in self.KEYWORDS:
            return ('KEYWORD', word_lower)

        try:
            if '.' in word:
                return ('NUMBER', float(word))
            else:
                return ('NUMBER', int(word))
        except ValueError:
            pass

        return ('IDENTIFIER', word_lower)


# ================================================================
#  STAGE 2: PARSER (Syntax Analysis)
# ================================================================
class Parser:
    """
    The Parser is the SECOND stage of the interpreter pipeline.

    Its job is to take the flat list of tokens from the Lexer
    and figure out WHAT KIND OF COMMAND the user typed. It then
    organizes the tokens into a structured dictionary that the
    Interpreter can easily execute.

    This structured dictionary is like a simple version of an
    AST (Abstract Syntax Tree) used in real compilers.

    The Parser enforces SYNTAX RULES:
        - Does the command have enough arguments?
        - Are the arguments the right type?
        - Is the command recognized?

    Grammar of BudgetLang (Informal):
    ──────────────────────────────────────────────────────────
      PROGRAM        → STATEMENT*
      STATEMENT      → INCOME_STMT | EXPENSE_STMT | LIMIT_STMT
                     | GOAL_STMT | SHOW_STMT | CHECK_STMT
                     | SUMMARY_STMT | PRINT_STMT | RESET_STMT
                     | HELP_STMT

      INCOME_STMT    → "income" IDENTIFIER NUMBER
      EXPENSE_STMT   → "expense" IDENTIFIER NUMBER
      LIMIT_STMT     → "limit" IDENTIFIER NUMBER
      GOAL_STMT      → "goal" NUMBER
      SHOW_STMT      → "show" ("balance"|"income"|"expenses")
                     | "show" "category" IDENTIFIER
      CHECK_STMT     → "check" ("goal" | "limits")
      SUMMARY_STMT   → "summary"
      PRINT_STMT     → "print" STRING
      RESET_STMT     → "reset"
      HELP_STMT      → "help"
    ──────────────────────────────────────────────────────────
    """

    def parse(self, tokens):
        """
        Main entry point for parsing.

        Examines the first token to determine which type of
        command this is, then delegates to a specialized
        parsing method.

        Parameters:
            tokens (list): List of (type, value) tuples from Lexer

        Returns:
            dict: Structured command dictionary

        Raises:
            SyntaxError: If command is unknown or malformed
        """
        if not tokens:
            return None

        token_type, token_value = tokens[0]

        # The first token must be a keyword (the command name)
        if token_type != 'KEYWORD':
            raise SyntaxError(
                f"Unknown command: '{token_value}'.\n"
                f"  Commands must start with a keyword.\n"
                f"  Type 'help' to see all commands."
            )

        # Route to the correct parsing method
        if token_value == 'income':
            return self._parse_income(tokens)
        elif token_value == 'expense':
            return self._parse_expense(tokens)
        elif token_value == 'limit':
            return self._parse_limit(tokens)
        elif token_value == 'goal':
            return self._parse_goal(tokens)
        elif token_value == 'show':
            return self._parse_show(tokens)
        elif token_value == 'check':
            return self._parse_check(tokens)
        elif token_value == 'summary':
            if len(tokens) != 1:
                raise SyntaxError("Usage: summary")
            return {'type': 'summary'}
        elif token_value == 'print':
            return self._parse_print(tokens)
        elif token_value == 'reset':
            if len(tokens) != 1:
                raise SyntaxError("Usage: reset")
            return {'type': 'reset'}
        elif token_value == 'help':
            if len(tokens) != 1:
                raise SyntaxError("Usage: help")
            return {'type': 'help'}
        else:
            raise SyntaxError(
                f"Unknown command: '{token_value}'.\n"
                f"  Type 'help' to see all commands."
            )

    # ── Private Parsing Methods ──────────────────────────────

    def _parse_income(self, tokens):
        if len(tokens) != 3:
            raise SyntaxError(
                "Invalid income command.\n"
                "  Usage:   income <source> <amount>\n"
                "  Example: income salary 3000"
            )

        source_type, source_value = tokens[1]
        amount_type, amount_value = tokens[2]

        if source_type != 'IDENTIFIER':
            raise SyntaxError(
                f"Expected a source name, got: '{source_value}'.\n"
                "  Example: income salary 3000"
            )

        if amount_type != 'NUMBER':
            raise SyntaxError(
                f"Amount must be a number, got: '{amount_value}'.\n"
                "  Example: income salary 3000"
            )

        return {
            'type': 'income',
            'source': source_value if source_type == 'IDENTIFIER'
                      else source_value,
            'amount': amount_value
        }

    def _parse_expense(self, tokens):
        if len(tokens) != 3:
            raise SyntaxError(
                "Invalid expense command.\n"
                "  Usage:   expense <category> <amount>\n"
                "  Example: expense food 250"
            )

        cat_type, cat_value = tokens[1]
        amt_type, amt_value = tokens[2]

        if cat_type != 'IDENTIFIER':
            raise SyntaxError(
                f"Expected a category name, got: '{cat_value}'.\n"
                "  Example: expense food 250"
            )

        if amt_type != 'NUMBER':
            raise SyntaxError(
                f"Amount must be a number, got: '{amt_value}'.\n"
                "  Example: expense food 250"
            )

        return {
            'type': 'expense',
            'category': cat_value if cat_type == 'IDENTIFIER'
                        else cat_value,
            'amount': amt_value
        }

    def _parse_limit(self, tokens):
        if len(tokens) != 3:
            raise SyntaxError(
                "Invalid limit command.\n"
                "  Usage:   limit <category> <amount>\n"
                "  Example: limit food 300"
            )

        cat_type, cat_value = tokens[1]
        amt_type, amt_value = tokens[2]

        if cat_type != 'IDENTIFIER':
            raise SyntaxError(
                f"Expected a category name, got: '{cat_value}'.\n"
                "  Example: limit food 300"
            )

        if amt_type != 'NUMBER':
            raise SyntaxError(
                f"Limit amount must be a number, got: '{amt_value}'.\n"
                "  Example: limit food 300"
            )

        return {
            'type': 'limit',
            'category': cat_value,
            'amount': amt_value
        }

    def _parse_goal(self, tokens):
        if len(tokens) != 2:
            raise SyntaxError(
                "Invalid goal command.\n"
                "  Usage:   goal <amount>\n"
                "  Example: goal 1000"
            )

        amt_type, amt_value = tokens[1]

        if amt_type != 'NUMBER':
            raise SyntaxError(
                f"Goal must be a number, got: '{amt_value}'.\n"
                "  Example: goal 1000"
            )

        return {
            'type': 'goal',
            'amount': amt_value
        }

    def _parse_show(self, tokens):
        if len(tokens) < 2:
            raise SyntaxError(
                "Show what?\n"
                "  Usage: show balance\n"
                "         show income\n"
                "         show expenses\n"
                "         show category <name>"
            )

        _, target = tokens[1]

        if target == 'balance':
            if len(tokens) != 2:
                raise SyntaxError("Usage: show balance")
            return {'type': 'show', 'target': 'balance'}

        elif target == 'income':
            if len(tokens) != 2:
                raise SyntaxError("Usage: show income")
            return {'type': 'show', 'target': 'income'}

        elif target == 'expenses':
            if len(tokens) != 2:
                raise SyntaxError("Usage: show expenses")
            return {'type': 'show', 'target': 'expenses'}

        elif target == 'category':
            if len(tokens) != 3:
                raise SyntaxError(
                    "Usage: show category <name>\n"
                    "Example: show category food"
                )
            name_type, cat_name = tokens[2]
            if name_type != 'IDENTIFIER':
                raise SyntaxError(
                    "Category name must be an identifier.\n"
                    "Example: show category food"
                )
            return {
                'type': 'show',
                'target': 'category',
                'name': cat_name
            }
        else:
            raise SyntaxError(
                f"Cannot show '{target}'.\n"
                "  Options: show balance | show income | "
                "show expenses | show category <name>"
            )

    def _parse_check(self, tokens):
        if len(tokens) != 2:
            raise SyntaxError(
                "Usage: check goal | check limits"
            )

        _, target = tokens[1]

        if target == 'goal':
            return {'type': 'check', 'target': 'goal'}
        elif target == 'limits':
            return {'type': 'check', 'target': 'limits'}
        else:
            raise SyntaxError(
                f"Cannot check '{target}'.\n"
                "  Usage: check goal | check limits"
            )

    def _parse_print(self, tokens):
        if len(tokens) != 2:
            raise SyntaxError(
                'Usage: print "your message"\n'
                'Example: print "Budget check complete"'
            )

        msg_type, msg_value = tokens[1]

        if msg_type != 'STRING':
            raise SyntaxError(
                "Print requires a quoted string.\n"
                '  Usage:   print "your message"\n'
                '  Example: print "Hello BudgetLang"'
            )

        return {
            'type': 'print',
            'message': msg_value
        }


# ================================================================
#  STAGE 3: INTERPRETER (Execution Engine)
# ================================================================
class Interpreter:
    """
    The Interpreter is the THIRD and final stage of the pipeline.

    Its job is to take the structured commands from the Parser
    and EXECUTE them — actually performing the operations,
    updating stored data, and producing output.

    The Interpreter maintains the PROGRAM STATE:
    ──────────────────────────────────────────────
      total_income       → running total of all income
      total_expenses     → running total of all expenses
      income_sources     → dictionary mapping source → amount
      expense_categories → dictionary mapping category → amount
      limits             → dictionary mapping category → max amount
      goal               → savings goal (number or None)
    ──────────────────────────────────────────────

    These data structures act as the "memory" of the program,
    similar to a symbol table in a real interpreter.

    Key CS Concepts Demonstrated:
      - State management (storing and updating data)
      - Dictionary data structure (key-value mapping)
      - Arithmetic operations (addition, subtraction)
      - Conditional logic (goal checks, limit checks)
      - Formatted output (aligned financial reports)
      - Error handling (runtime error detection)
    """

    def __init__(self):
        """
        Initializes all program state to empty/zero values.
        This is called once when the interpreter starts.
        """
        # ── Financial Data Storage ───────────────────────
        self.total_income = 0          # Sum of all income
        self.total_expenses = 0        # Sum of all expenses

        # ── Detailed Tracking (Dictionaries) ─────────────
        # These use dictionaries to group amounts by name.
        # Example: {'salary': 3000, 'freelance': 500}
        self.income_sources = {}       # source_name → total amount
        self.expense_categories = {}   # category_name → total amount

        # ── Budget Controls ──────────────────────────────
        self.limits = {}               # category_name → max allowed
        self.goal = None               # savings target (or None)

    def execute(self, command):
        """
        Main entry point. Routes each parsed command to
        its corresponding execution method.

        Parameters:
            command (dict): Structured command from Parser

        Returns:
            Result of the command (varies by type)

        Raises:
            RuntimeError: If a runtime error occurs
        """
        if command is None:
            return None

        cmd_type = command['type']

        # ── Command Routing Table ────────────────────────
        # Maps command type strings to handler methods
        if cmd_type == 'income':
            return self._exec_income(command)
        elif cmd_type == 'expense':
            return self._exec_expense(command)
        elif cmd_type == 'limit':
            return self._exec_limit(command)
        elif cmd_type == 'goal':
            return self._exec_goal(command)
        elif cmd_type == 'show':
            return self._exec_show(command)
        elif cmd_type == 'check':
            return self._exec_check(command)
        elif cmd_type == 'summary':
            return self._exec_summary()
        elif cmd_type == 'print':
            return self._exec_print(command)
        elif cmd_type == 'reset':
            return self._exec_reset()
        elif cmd_type == 'help':
            return self._exec_help()
        else:
            raise RuntimeError(f"Unknown command type: {cmd_type}")

    # ════════════════════════════════════════════════════════
    #  COMMAND EXECUTORS
    # ════════════════════════════════════════════════════════

    def _exec_income(self, cmd):
        """
        Executes: income <source> <amount>

        Actions:
            1. Validate amount is positive
            2. Add amount to total_income
            3. Add/update the source in income_sources dict
            4. Display confirmation message

        Example:
            income salary 3000
            → total_income becomes 3000
            → income_sources becomes {'salary': 3000}
        """
        source = cmd['source']
        amount = cmd['amount']

        # ── Validation ──
        if amount <= 0:
            raise RuntimeError(
                "Amount must be positive.\n"
                "  You entered: " + str(amount)
            )

        # ── Update State ──
        self.total_income += amount

        # Add to source tracking dictionary
        # If source already exists, add to its total
        # If source is new, create it with this amount
        if source in self.income_sources:
            self.income_sources[source] += amount
        else:
            self.income_sources[source] = amount

        # ── Output ──
        print(f"  [+] Income recorded: ${amount:.2f} "
              f"from {source}")

        return amount

    def _exec_expense(self, cmd):
        """
        Executes: expense <category> <amount>

        Actions:
            1. Validate amount is positive
            2. Add amount to total_expenses
            3. Add/update the category in expense_categories dict
            4. Display confirmation message

        Example:
            expense food 250
            → total_expenses becomes 250
            → expense_categories becomes {'food': 250}
        """
        category = cmd['category']
        amount = cmd['amount']

        # ── Validation ──
        if amount <= 0:
            raise RuntimeError(
                "Amount must be positive.\n"
                "  You entered: " + str(amount)
            )

        # ── Update State ──
        self.total_expenses += amount

        # Add to category tracking dictionary
        if category in self.expense_categories:
            self.expense_categories[category] += amount
        else:
            self.expense_categories[category] = amount

        # ── Output ──
        print(f"  [-] Expense recorded: ${amount:.2f} "
              f"for {category}")

        return amount

    def _exec_limit(self, cmd):
        """
        Executes: limit <category> <amount>

        Stores a maximum spending limit for a category.
        Used later by 'check limits' to detect overspending.

        Example:
            limit food 300
            → limits becomes {'food': 300}
        """
        category = cmd['category']
        amount = cmd['amount']

        if amount <= 0:
            raise RuntimeError("Limit must be a positive number.")

        self.limits[category] = amount
        print(f"  [!] Budget limit set: {category} "
              f"max ${amount:.2f}")

        return amount

    def _exec_goal(self, cmd):
        """
        Executes: goal <amount>

        Sets a savings goal. The balance (income - expenses)
        will be compared against this goal when user runs
        'check goal'.

        Example:
            goal 1000
            → goal becomes 1000
        """
        amount = cmd['amount']

        if amount <= 0:
            raise RuntimeError("Goal must be a positive number.")

        self.goal = amount
        print(f"  [*] Savings goal set: ${amount:.2f}")

        return amount

    def _exec_show(self, cmd):
        target = cmd['target']

        if target == 'balance':
            balance = self.total_income - self.total_expenses
            status = "SURPLUS" if balance >= 0 else "DEFICIT"
            print(f"  Balance: ${balance:.2f} ({status})")
            return balance

        elif target == 'income':
            print(f"  Total Income: ${self.total_income:.2f}")
            return self.total_income

        elif target == 'expenses':
            print(f"  Total Expenses: ${self.total_expenses:.2f}")
            return self.total_expenses

        elif target == 'category':
            name = cmd['name']

            if name in self.expense_categories:
                amount = self.expense_categories[name]
                print(f"  {name.capitalize()}: ${amount:.2f}")

                if name in self.limits:
                    limit = self.limits[name]
                    remaining = limit - amount
                    if remaining >= 0:
                        print(f"  Budget remaining: "
                              f"${remaining:.2f} of ${limit:.2f}")
                    else:
                        print(f"  OVER BUDGET by: "
                              f"${abs(remaining):.2f}")
                return amount

            else:
                raise RuntimeError(
                    f"Category '{name}' not found.\n"
                    f"  No expense recorded for '{name}'."
                )

    def _exec_check(self, cmd):
        """
        Executes check commands:
            check goal   → compares balance against savings goal
            check limits → compares each category against its limit

        This demonstrates CONDITIONAL LOGIC in the interpreter:
        the output changes based on comparing values.
        """
        target = cmd['target']

        if target == 'goal':
            return self._check_goal()
        elif target == 'limits':
            return self._check_limits()

    def _check_goal(self):
        """
        Compares current balance against the savings goal.

        Logic:
            balance = total_income - total_expenses
            if balance >= goal → Goal reached
            if balance < goal  → Goal not reached, show shortfall
        """
        # ── Validate that a goal exists ──
        if self.goal is None:
            raise RuntimeError(
                "No savings goal set.\n"
                "  Use 'goal <amount>' to set one.\n"
                "  Example: goal 1000"
            )

        balance = self.total_income - self.total_expenses

        print("  ┌─────────────────────────────────┐")

        if balance >= self.goal:
            surplus = balance - self.goal
            print("  │     ✓ GOAL REACHED!             │")
            print("  ├─────────────────────────────────┤")
            print(f"  │  Balance:  ${balance:>10.2f}        │")
            print(f"  │  Goal:     ${self.goal:>10.2f}        │")
            print(f"  │  Surplus:  ${surplus:>10.2f}        │")
        else:
            needed = self.goal - balance
            print("  │     ✗ GOAL NOT REACHED          │")
            print("  ├─────────────────────────────────┤")
            print(f"  │  Balance:  ${balance:>10.2f}        │")
            print(f"  │  Goal:     ${self.goal:>10.2f}        │")
            print(f"  │  Needed:   ${needed:>10.2f}        │")

        print("  └─────────────────────────────────┘")

        return balance >= self.goal

    def _check_limits(self):
        """
        Checks ALL category limits against actual spending.

        For each limit that was set:
            - Compare category spending to the limit
            - Report OK or EXCEEDED

        If no limits are set, inform the user.
        """
        if not self.limits:
            raise RuntimeError(
                "No budget limits set.\n"
                "  Use 'limit <category> <amount>' to set one.\n"
                "  Example: limit food 300"
            )

        print("  ┌───────────────────────────────────────┐")
        print("  │         BUDGET LIMIT CHECK             │")
        print("  ├───────────────────────────────────────┤")

        all_ok = True

        for category, limit in self.limits.items():
            # Get actual spending for this category (0 if none)
            spent = self.expense_categories.get(category, 0)
            remaining = limit - spent

            if spent > limit:
                over = spent - limit
                status = f"OVER by ${over:.2f}"
                marker = "✗"
                all_ok = False
            elif spent == limit:
                status = "AT LIMIT"
                marker = "!"
            else:
                status = f"OK (${remaining:.2f} left)"
                marker = "✓"

            print(f"  │  {marker} {category:<12} "
                  f"${spent:>8.2f} / ${limit:>8.2f}  │")
            print(f"  │    {status:<35}│")

        print("  └───────────────────────────────────────┘")

        return all_ok

    def _exec_summary(self):
        """
        Generates a COMPLETE financial summary report.

        This is the most complex output command. It shows:
            1. Income breakdown by source
            2. Expense breakdown by category
            3. Overall balance
            4. Goal status (if set)
            5. Limit status (if set)

        CS Concepts demonstrated:
            - Dictionary iteration (looping through key-value pairs)
            - Data aggregation (summing grouped values)
            - Formatted string output (aligned columns)
            - Conditional display (only show goal if set)
        """
        balance = self.total_income - self.total_expenses

        print()
        print("  ╔═══════════════════════════════════════╗")
        print("  ║       FINANCIAL SUMMARY REPORT        ║")
        print("  ╠═══════════════════════════════════════╣")

        # ── Income Section ──
        print("  ║  INCOME                               ║")
        print("  ║  ─────────────────────────────────     ║")

        if self.income_sources:
            for source, amount in self.income_sources.items():
                print(f"  ║    {source:<18} "
                      f"${amount:>10.2f}     ║")
        else:
            print("  ║    (no income recorded)               ║")

        print(f"  ║    {'TOTAL':<18} "
              f"${self.total_income:>10.2f}     ║")

        print("  ╠═══════════════════════════════════════╣")

        # ── Expenses Section ──
        print("  ║  EXPENSES                             ║")
        print("  ║  ─────────────────────────────────     ║")

        if self.expense_categories:
            for category, amount in self.expense_categories.items():
                # Show limit status next to category if limit exists
                if category in self.limits:
                    limit = self.limits[category]
                    if amount > limit:
                        flag = " OVER!"
                    else:
                        flag = " OK"
                else:
                    flag = ""

                print(f"  ║    {category:<18} "
                      f"${amount:>10.2f}{flag:<5}║")
        else:
            print("  ║    (no expenses recorded)             ║")

        print(f"  ║    {'TOTAL':<18} "
              f"${self.total_expenses:>10.2f}     ║")

        print("  ╠═══════════════════════════════════════╣")

        # ── Balance Section ──
        status = "SURPLUS" if balance >= 0 else "DEFICIT"
        print(f"  ║  BALANCE: ${balance:>10.2f}  "
              f"({status:<8})    ║")

        # ── Goal Section (only if goal is set) ──
        if self.goal is not None:
            if balance >= self.goal:
                goal_status = "REACHED"
            else:
                goal_status = "NOT MET"
            print(f"  ║  GOAL:    ${self.goal:>10.2f}  "
                  f"({goal_status:<8})    ║")

        print("  ╚═══════════════════════════════════════╝")
        print()

        return balance

    def _exec_print(self, cmd):
        """
        Executes: print "message"

        Simply outputs the user's message to the terminal.
        This allows programs to include custom labels and
        section headers for readability.
        """
        message = cmd['message']
        print(f"  {message}")
        return message

    def _exec_reset(self):
        """
        Clears ALL stored data, resetting the interpreter
        to its initial state.

        This reinitializes all data structures to their
        default values, as if the program just started.
        """
        self.total_income = 0
        self.total_expenses = 0
        self.income_sources = {}
        self.expense_categories = {}
        self.limits = {}
        self.goal = None

        print("  [!] All data has been cleared.")
        return None

    def _exec_help(self):
        """
        Displays all available commands and their syntax.
        Acts as a built-in reference manual.
        """
        print()
        print("  ┌───────────────────────────────────────────┐")
        print("  │          BUDGETLANG COMMANDS               │")
        print("  ├───────────────────────────────────────────┤")
        print("  │                                           │")
        print("  │  income <source> <amount>                 │")
        print("  │     Record income                         │")
        print("  │     Example: income salary 3000           │")
        print("  │                                           │")
        print("  │  expense <category> <amount>              │")
        print("  │     Record an expense                     │")
        print("  │     Example: expense food 250             │")
        print("  │                                           │")
        print("  │  show balance                             │")
        print("  │     Show current balance                  │")
        print("  │                                           │")
        print("  │  show income                              │")
        print("  │     Show total income                     │")
        print("  │                                           │")
        print("  │  show expenses                            │")
        print("  │     Show total expenses                   │")
        print("  │                                           │")
        print("  │  show category <name>                     │")
        print("  │     Show spending for a category          │")
        print("  │     Example: show category food           │")
        print("  │                                           │")
        print("  │  limit <category> <amount>                │")
        print("  │     Set a budget limit                    │")
        print("  │     Example: limit food 300               │")
        print("  │                                           │")
        print("  │  goal <amount>                            │")
        print("  │     Set a savings goal                    │")
        print("  │     Example: goal 1000                    │")
        print("  │                                           │")
        print("  │  check goal                               │")
        print("  │     Check if savings goal is met          │")
        print("  │                                           │")
        print("  │  check limits                             │")
        print("  │     Check all budget limits               │")
        print("  │                                           │")
        print('  │  print "message"                          │')
        print("  │     Display a message                     │")
        print("  │                                           │")
        print("  │  summary                                  │")
        print("  │     Full financial report                 │")
        print("  │                                           │")
        print("  │  reset                                    │")
        print("  │     Clear all data                        │")
        print("  │                                           │")
        print("  │  help                                     │")
        print("  │     Show this help message                │")
        print("  │                                           │")
        print("  │  quit / exit                              │")
        print("  │     Exit BudgetLang                       │")
        print("  │                                           │")
        print("  └───────────────────────────────────────────┘")
        print()
        return None


# ================================================================
#  MAIN PROGRAM: BudgetLang Engine
# ================================================================
class BudgetLang:
    """
    The main engine that connects all three stages:
        LEXER → PARSER → INTERPRETER

    This class provides two modes of operation:
        1. REPL (Read-Eval-Print Loop) — interactive terminal
        2. File execution — runs .bl or .budgetlang files

    The REPL is similar to how Python's interactive mode works:
        - User types a command
        - System processes it immediately
        - Result is displayed
        - Prompt appears again for next command
    """

    def __init__(self):
        """Creates instances of all three pipeline stages."""
        self.lexer = Lexer()
        self.parser = Parser()
        self.interpreter = Interpreter()

    def run_line(self, line):
        """
        Processes a single line of BudgetLang code through
        the complete three-stage pipeline.

        Pipeline:
            raw text → LEXER → tokens → PARSER → command → INTERPRETER → result

        Parameters:
            line (str): One line of BudgetLang source code

        Returns:
            The result of executing the command
        """
        # Skip empty lines and comments
        line = line.strip()
        if not line or line.startswith('#'):
            return None

        # STAGE 1: Lexical Analysis (Tokenization)
        tokens = self.lexer.tokenize(line)

        # STAGE 2: Syntax Analysis (Parsing)
        command = self.parser.parse(tokens)

        # STAGE 3: Execution (Interpretation)
        result = self.interpreter.execute(command)

        return result

    def run_file(self, filename):
        """
        Executes a BudgetLang program file line by line.

        Each line is processed through the full pipeline.
        Comments (lines starting with #) are skipped.
        Errors are caught and reported with line numbers.

        Parameters:
            filename (str): Path to the .bl file
        """
        print()
        print(f"  Running program: {filename}")
        print("  " + "=" * 45)

        try:
            with open(filename, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()

                    # Skip empty lines and comments
                    if not line or line.startswith('#'):
                        continue

                    try:
                        self.run_line(line)
                    except (SyntaxError, RuntimeError) as e:
                        print(f"  ERROR on line {line_num}: {e}")

        except FileNotFoundError:
            print(f"  ERROR: File '{filename}' not found.")
            print("  Make sure the file exists and the "
                  "path is correct.")

        print("  " + "=" * 45)
        print("  Program finished.")
        print()

    def repl(self):
        """
        Interactive Read-Eval-Print Loop (REPL).

        This is the main user interface of BudgetLang.
        It continuously:
            1. Displays a prompt
            2. Reads user input
            3. Processes the command
            4. Shows the result
            5. Repeats until user types 'quit' or 'exit'

        The REPL includes:
            - Welcome banner with language information
            - Error handling (catches and displays errors)
            - Graceful exit on Ctrl+C or Ctrl+D
        """
        # ── Welcome Banner ──
        print()
        print("  ╔═══════════════════════════════════════════╗")
        print("  ║                                           ║")
        print("  ║          BUDGETLANG v1.0                  ║")
        print("  ║     Tiny Personal Finance Language         ║")
        print("  ║                                           ║")
        print("  ╠═══════════════════════════════════════════╣")
        print("  ║                                           ║")
        print("  ║  A domain-specific language for tracking  ║")
        print("  ║  income, expenses, budgets, and savings.  ║")
        print("  ║                                           ║")
        print("  ║  Inspired by modern fintech applications  ║")
        print("  ║  and digital budgeting tools.             ║")
        print("  ║                                           ║")
        print("  ║  Type 'help' for all commands.            ║")
        print("  ║  Type 'quit' or 'exit' to leave.          ║")
        print("  ║                                           ║")
        print("  ╚═══════════════════════════════════════════╝")
        print()

        # ── Main Loop ──
        while True:
            try:
                # Display prompt and read input
                user_input = input("  BudgetLang > ")
            except (EOFError, KeyboardInterrupt):
                # Handle Ctrl+C and Ctrl+D gracefully
                print("\n  Goodbye! Thank you for using BudgetLang.")
                break

            # Check for exit commands
            cleaned = user_input.strip().lower()
            if cleaned in ('quit', 'exit'):
                print("  Goodbye! Thank you for using BudgetLang.")
                break

            # Skip empty input
            if not cleaned:
                continue

            # Process the command with error handling
            try:
                self.run_line(user_input)
            except SyntaxError as e:
                print(f"  SYNTAX ERROR: {e}")
            except RuntimeError as e:
                print(f"  RUNTIME ERROR: {e}")
            except Exception as e:
                print(f"  UNEXPECTED ERROR: {e}")


# ================================================================
#  ENTRY POINT
# ================================================================
import sys

if __name__ == '__main__':
    # Create the BudgetLang engine
    lang = BudgetLang()

    # Check if a filename was provided as command line argument
    if len(sys.argv) > 1:
        # FILE MODE: python budgetlang.py mybudget.bl
        lang.run_file(sys.argv[1])
    else:
        # INTERACTIVE MODE: python budgetlang.py
        lang.repl()