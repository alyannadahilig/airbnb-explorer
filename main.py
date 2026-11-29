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

def add_listing():
    print("\n~~~~~~ ADD A NEW LISTING ~~~~~~\n")
    #collect information about the new listing
    name = input("Enter listing name: ").strip()
    country = input("Enter country: ").strip()
    city = input("Enter city: ").strip()
    property_type = input("Enter property type: ").strip()

    #keep track of fields that were left empty
    missing_fields = []

    if name == "":
        missing_fields.append("Listing name")
    if country == "":
        missing_fields.append("Country")
    if city == "":
        missing_fields.append("City")
    if property_type == "":
        missing_fields.append("Property type")

    #let the user know which fields are missing info
    if len(missing_fields) > 0:
        print("\nUnable to create your listing due to missing information:")
        for field in missing_fields:
            print("->", field)
        return

    try:
        price = float(input("Enter price per night: "))
        guests = int(input("Enter maximum number of guests: "))

        #check if the price is valid
        if not 0 < price < float("inf"):
            print("Price must be a valid number greater than 0.")
            return

        #check if the guest capacity is valid
        if guests < 1:
            print("The listing must be able to accommodate at least 1 guest.")
            return

        #organize the user's input
        new_listing = {
            "name": name,
            "address": {
                "country": country,
                "market": city
            },
            "property_type": property_type,
            "price": price,
            "accommodates": guests
        }

        #insert the listing into the listings set
        result = collection.insert_one(new_listing)

        #check that the listing was added
        print("\nListing successfully added!")
        print("Listing Name:", name)
        print("Listing ID:", result.inserted_id)

    #handle invalid numerical input
    except ValueError:
        print("Please enter a valid price and a whole number for guests.")

    #handle errors when adding the document to MongoDB
    except PyMongoError:
        print("Unable to save the listing to the Airbnb database.")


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
        elif choice == "2":
            add_listing()
        elif choice in ["3", "4", "5", "6", "7", "8"]:
            print("to be implemented")
        else:
            print("Invalid choice, please try again and choose 1-9.")

if __name__ == "__main__":
    main()
