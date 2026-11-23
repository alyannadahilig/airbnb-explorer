import os
import certifi
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError

#load the connection string from .env file
load_dotenv()

try:
    #connect to MongoDB Atlas
    client = MongoClient(
        os.environ["MONGO_URI"],
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=5000)

    #check that the connection works
    client.admin.command("ping")

    #select the database and listings collection
    db = client["airbnb_explorer"]
    collection = db["listings"]

    print("Successfully connected to MongoDB Atlas!")

#handle connection errors 
except (PyMongoError, KeyError) as error:
    print("Database connection failed:", error)
    raise SystemExit(1)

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
