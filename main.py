
import importlib
import inspect
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

# Register all SQLAlchemy models
import models.member
import models.fitness_goal
import models.health_metric
import models.invoice
import models.invoice_line_item
import models.payment
import models.admin_staff
import models.trainer
import models.trainer_availability
import models.room
import models.pt_session
import models.group_class
import models.class_registration


ROLES = {
    "1": {
        "name": "Member",
        "modules": [
            "app.member_operations",
            "app.dashboard_operations",
            "app.pt_session_operations",
            "app.class_registration_operations"
        ]
    },
    "2": {
        "name": "Trainer",
        "modules": [
            "app.trainer_operations"
        ]
    },
    "3": {
        "name": "Administrative Staff",
        "modules": [
            "app.room_class_operations",
            "app.billing_operations"
        ]
    }
}


# Internal functions should not appear in the menu
HIDDEN_FUNCTIONS = {
    "has_sessions_in_window",
    "overlapping_pt_sessions",
    "create_member_dashboard_view",
     "register_for_class"
}


def get_functions(module_name):
    module = importlib.import_module(module_name)

    return [
        (name, func)
        for name, func in inspect.getmembers(module, inspect.isfunction)
        if func.__module__ == module.__name__
        and not name.startswith("_")
        and name not in HIDDEN_FUNCTIONS
        and "session" not in inspect.signature(func).parameters
    ]


def convert_input(value, parameter):
    name = parameter.name.lower()
    annotation = parameter.annotation

    if annotation is int or name.endswith("_id") or name in (
        "capacity", "heart_rate"
    ):
        return int(value)

    if annotation is Decimal or name in (
        "amount", "amount_paid", "target_value",
        "height", "weight"
    ):
        return Decimal(value)

    if annotation is float:
        return float(value)

    if annotation is datetime or "time" in name:
        return datetime.fromisoformat(value)

    if annotation is date or "date" in name:
        return date.fromisoformat(value)

    return value


def display_result(result):
    if result is None:
        print("No result returned.")
        return

    if isinstance(result, list):
        if not result:
            print("No records found.")
            return

        for item in result:
            display_result(item)
        return

    if isinstance(result, dict):
        for key, value in result.items():
            print(f"{key}: {value}")
        return

    if hasattr(result, "__table__"):
        for column in result.__table__.columns:
            print(f"{column.name}: {getattr(result, column.name)}")
        print()
        return

    print("Result:", result)


def run_function(name, func):
    print(f"\n--- {name.replace('_', ' ').title()} ---")

    signature = inspect.signature(func)
    arguments = {}

    for parameter in signature.parameters.values():
        if parameter.kind not in (
            inspect.Parameter.POSITIONAL_OR_KEYWORD,
            inspect.Parameter.KEYWORD_ONLY
        ):
            print("Unsupported parameters.")
            return

        prompt = parameter.name

        if parameter.default is not inspect.Parameter.empty:
            prompt += " (Enter to skip)"

        value = input(f"{prompt}: ").strip()

        if not value:
            if parameter.default is not inspect.Parameter.empty:
                continue
            print(f"{parameter.name} is required.")
            return

        try:
            arguments[parameter.name] = convert_input(
                value, parameter
            )
        except (ValueError, TypeError, OverflowError, InvalidOperation):
            print(f"Invalid value for {parameter.name}")
            return

    try:
        result = func(**arguments)
        display_result(result)

    except Exception as error:
        print("Operation failed:", error)


def role_menu(role):
    functions = []

    for module_name in role["modules"]:
        try:
            functions.extend(get_functions(module_name))
        except Exception as error:
            print(f"Could not load {module_name}: {error}")

    while True:
        print(f"\n=== {role['name'].upper()} MENU ===")

        for number, (name, _) in enumerate(functions, start=1):
            print(f"{number}. {name.replace('_', ' ').title()}")

        print("0. Back")

        choice = input("Choose an operation: ").strip()

        if choice == "0":
            return

        if not choice.isdigit():
            print("Invalid choice.")
            continue

        index = int(choice) - 1

        if 0 <= index < len(functions):
            name, func = functions[index]
            run_function(name, func)
        else:
            print("Invalid choice.")


def main():

    #set up the database: tables, trigger and index (trainer_operations), then the dashboard view
    import app.trainer_operations
    from app.dashboard_operations import create_member_dashboard_view
    create_member_dashboard_view()

    while True:
        print("\n=== HEALTH & FITNESS CLUB ===")
        print("1. Member")
        print("2. Trainer")
        print("3. Administrative Staff")
        print("0. Exit")

        choice = input("Choose a role: ").strip()

        if choice == "0":
            print("Goodbye!")
            break

        if choice in ROLES:
            role_menu(ROLES[choice])
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
