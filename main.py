def main():
    while True:
        print("\n~~~~~~ WELCOME TO THE AIRBNB EXPLORER ~~~~~~")
        print("1. View listings")
        print("2. Add a listing")
        print("3. Update a listing")
        print("4. Delete a listing")
        print("5. Search by country")
        print("6. Search by city")
        print("7. Search by property type")
        print("8. Search by number of guests")
        print("9. Exit")

        choice = input("\nPlease enter your choice: ")

        if choice == "9":
            print("Thank you & goodbye!")
            break
        elif choice in ["1", "2", "3", "4", "5", "6", "7", "8"]:
            print("to be implemented")
        else:
            print("Invalid choice, please try again and choose 1-9.")

if __name__ == "__main__":
    main()
