import math


def add(first_number, second_number):
    return first_number + second_number


def subtract(first_number, second_number):
    return first_number - second_number


def multiply(first_number, second_number):
    return first_number * second_number


def divide(first_number, second_number):
    if second_number == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return first_number / second_number


def modulus(first_number, second_number):
    if second_number == 0:
        raise ZeroDivisionError("Cannot find a remainder with zero.")
    return first_number % second_number


def power(first_number, second_number):
    return first_number ** second_number


def square_root(number):
    if number < 0:
        raise ValueError("Cannot find the square root of a negative number.")
    return math.sqrt(number)


def get_number(prompt):
    """Ask for a number until the user enters a valid integer or decimal."""
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Please enter a valid number.")


def show_menu():
    print("\nPython Calculator")
    print("1. Addition")
    print("2. Subtraction")
    print("3. Multiplication")
    print("4. Division")
    print("5. Modulus")
    print("6. Power")
    print("7. Square root")
    print("8. Exit")


def main():
    while True:
        show_menu()
        choice = input("Choose an option (1-8): ").strip()

        if choice == "8":
            print("Goodbye!")
            break

        if choice not in {"1", "2", "3", "4", "5", "6", "7"}:
            print("Invalid menu choice. Please choose a number from 1 to 8.")
            continue

        if choice == "7":
            number = get_number("Enter a number: ")
            try:
                result = square_root(number)
                print(f"Result: {result}")
            except ValueError as error:
                print(error)
            continue

        first_number = get_number("Enter the first number: ")
        second_number = get_number("Enter the second number: ")

        try:
            if choice == "1":
                result = add(first_number, second_number)
            elif choice == "2":
                result = subtract(first_number, second_number)
            elif choice == "3":
                result = multiply(first_number, second_number)
            elif choice == "4":
                result = divide(first_number, second_number)
            elif choice == "5":
                result = modulus(first_number, second_number)
            else:
                result = power(first_number, second_number)

            print(f"Result: {result}")
        except ZeroDivisionError as error:
            print(error)


if __name__ == "__main__":
    main()
