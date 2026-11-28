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


#display airbnb listings
def view_listings():
    listings = collection.find().limit(15) #first 15 listings from the set

    #display information from each listing
    for listing in listings:
        print("\nListing ID number:", listing.get("_id"))
        print("Name:", listing.get("name"))
        print("Country:", listing.get("address", {}).get("country"))
        print("City:", listing.get("address", {}).get("market"))
        print("Property Type:", listing.get("property_type"))
        print("Price:", listing.get("price"))
        print("Number of Guests:", listing.get("accommodates"))


def main():
    while True:
        print("\n~~~~~~ WELCOME TO THE AIRBNB EXPLORER ~~~~~~\n")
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
        elif choice == "1":
            view_listings()
        elif choice in ["2", "3", "4", "5", "6", "7", "8"]:
            print("to be implemented")
        else:
            print("Invalid choice, please try again and choose 1-9.")

if __name__ == "__main__":
    main()
