import os
import certifi
import random
import time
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

    print("you're connected to MongoDB Atlas!")

#handle connection errors 
except (PyMongoError, KeyError) as error:
    print("Database connection failed:", error)
    raise SystemExit(1)


#display airbnb listings
def view_listings():
    print("\n~~~~~~ AIRBNB LISTINGS ~~~~~~\n")

    try:
        #retrieve the first 15 listings from the collection
        listings = list(collection.find().limit(15))

        #check if there are any listings
        if not listings:
            print("No listings were found.")
            return

        #display information from each listing
        for listing in listings:
            print("\nListing ID:", listing.get("_id"))
            print("Name:", listing.get("name"))
            print("Country:", listing.get("address", {}).get("country"))
            print("City:", listing.get("address", {}).get("market"))
            print("Property Type:", listing.get("property_type"))
            print("Price:", listing.get("price"))
            print("Number of Guests:", listing.get("accommodates"))

    #handle errors when retrieving listings
    except PyMongoError:
        print("\nUnable to retrieve listings :( Please try again.")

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

        #generate a listing ID
        listing_id = str(random.randint(10000000, 99999999))

        #generate another id if it already exists
        while collection.find_one({"_id": listing_id}) is not None:
            listing_id = str(random.randint(10000000, 99999999))

        #organize the user's input
        new_listing = {
            "_id": listing_id,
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

def update_listing():
    print("\n~~~~~~ UPDATE A LISTING ~~~~~~\n")

    listing_id = input("Enter listing ID: ").strip()

    try:
        #find the listing using the id
        listing = collection.find_one({"_id": listing_id})

        if listing is None:
            print("Listing cannot be found :(")
            return

        print("\nListing Name:", listing["name"])
        print("Leave a field blank to keep its current information.\n")

        #collect updated information
        name = input("New listing name: ").strip()
        country = input("New country: ").strip()
        city = input("New city: ").strip()
        property_type = input("New property type: ").strip()
        price = input("New price per night: ").strip()
        guests = input("New maximum number of guests: ").strip()

        #store the fields the user wants to update
        changes = {}

        if name:
            changes["name"] = name
        if country:
            changes["address.country"] = country
        if city:
            changes["address.market"] = city
        if property_type:
            changes["property_type"] = property_type
        if price:
            if not 0 < float(price) < float("inf"):
                print("Price must be a valid number greater than 0.")
                return
            changes["price"] = float(price)
        if guests:
            if int(guests) < 1:
                print("The listing must be able to accommodate at least 1 guest.")
                return
            changes["accommodates"] = int(guests)

        #check if the user entered any changes
        if not changes:
            print("\nNo new information was entered.")
            return

        #update the listing in MongoDB
        result = collection.update_one(
            {"_id": listing["_id"]},
            {"$set": changes}
        )

        if result.modified_count > 0:
            print("\nListing has been successfully updated!")
        else:
            print("\nNo updates have been made.")

    except ValueError:
        print("Please enter valid numbers.")

    except PyMongoError:
        print("Unable to update information.")

def delete_listing():
    print("\n~~~~~~ DELETE A LISTING ~~~~~~\n")

    #ask the user for the id of the listing they want to delete
    listing_id = input("Enter listing ID: ").strip()

    try:
        #search for the listing
        listing = collection.find_one({"_id": listing_id})

        #check if the listing was found
        if listing is None:
            print("\nNo listing was found with that ID.")
            return

        print("\nListing Name:", listing["name"])

        #ensure the user wants to delete the listing
        confirm = input("\nAre you sure you would like to delete this listing? (yes/no): ").strip().lower()

        if confirm == "yes":
            #remove the listing from the database
            result = collection.delete_one({"_id": listing["_id"]})

            if result.deleted_count > 0:
                print("\nListing has been successfully deleted!")
            else:
                print("\nNo listing was deleted.")
        else:
            print("\nDeletion aborted.")

    except PyMongoError:
        print("\nUnable to delete the listing. Please try again.")

def search_by_country():
    print("\n~~~~~~ SEARCH BY COUNTRY ~~~~~~\n")

    #ask the user what country they want to find listings in
    country = input("Enter your desired country: ").strip()

    #make sure the country field is not empty
    if country == "":
        print("\nPlease enter a country to search for.")
        return

    #validate the country entered
    if not any(char.isalpha() for char in country):
        print("\nPlease enter a valid country.")
        return

    try:
        #find up to 15 listings that match the country entered
        listings = list(collection.find({"address.country": country}).limit(15))

        if not listings:
            print("\nNo listings were found in", country)
            return

        #display the listings found in the country
        print("\nShowing the listings in", country)

        for listing in listings:
            print("\nListing ID:", listing.get("_id"))
            print("Name:", listing.get("name"))
            print("Country:", listing.get("address", {}).get("country"))
            print("City:", listing.get("address", {}).get("market"))
            print("Property Type:", listing.get("property_type"))
            print("Price:", listing.get("price"))
            print("Number of Guests:", listing.get("accommodates"))

    #handle errors when retrieving listings
    except PyMongoError:
        print("\nUnable to retrieve listings :( Please try again.")

def search_by_city():
    print("\n~~~~~~ SEARCH BY CITY ~~~~~~\n")

    #ask the user what city they want to find listings in
    city = input("Enter your desired city: ").strip()

    #make sure the city field is not empt
    if city == "":
        print("\nPlease enter a city to search for.")
        return

    #validate the city entered
    if not any(char.isalpha() for char in city):
        print("\nPlease enter a valid city.")
        return

    try:
        #find up to 15 listings in the specified city
        listings = list(collection.find({"address.market": city}).limit(15))

        #check if there are any matching listings
        if not listings:
            print("\nNo listings were found in", city)
            return

        #display the listings found in the city
        print("\nShowing the listings in", city)

        for listing in listings:
            print("\nListing ID:", listing.get("_id"))
            print("Name:", listing.get("name"))
            print("Country:", listing.get("address", {}).get("country"))
            print("City:", listing.get("address", {}).get("market"))
            print("Property Type:", listing.get("property_type"))
            print("Price:", listing.get("price"))
            print("Number of Guests:", listing.get("accommodates"))

    #handle errors when retrieving listings
    except PyMongoError:
        print("\nUnable to retrieve listings :( Please try again.")

def search_by_preferences():
    print("\n~~~~~~ SEARCH BY PREFERENCES ~~~~~~\n")

    #ask the user what city they want to find listings in
    city = input("Enter city: ").strip()

    #validate the city entered
    if not any(char.isalpha() for char in city):
        print("\nPlease enter a valid city.")
        return

    try:
        #retrieve all property types from the collection
        property_types = collection.distinct("property_type")

        #display the available property types
        print("\nAvailable property types:")

        for property_type in sorted(property_types):
            print("-", property_type)

        #collect the user's remaining preferences
        property_type = input("\nEnter property type: ").strip()

        #check if the property type is available
        if property_type not in property_types:
            print("\nPlease select a valid property type from the list.")
            return

        guests = int(input("Enter number of guests: "))

        #make sure all fields are filled in
        if city == "" or property_type == "":
            print("\nAll fields must be filled in.")
            return

        if guests < 1:
            print("\nNumber of guests must be at least 1.")
            return

        #find up to 15 listings that match the user's preferences
        listings = list(collection.find({
            "address.market": city,
            "property_type": property_type,
            "accommodates": {"$gte": guests}
        }).limit(15))

        #check if there are any matching listings
        if not listings:
            print("\nNo listings were found matching your preferences.")
            return

        #display the matching listings
        print("\nShowing listings that match your preferences:")

        for listing in listings:
            print("\nListing ID:", listing.get("_id"))
            print("Name:", listing.get("name"))
            print("Country:", listing.get("address", {}).get("country"))
            print("City:", listing.get("address", {}).get("market"))
            print("Property Type:", listing.get("property_type"))
            print("Price:", listing.get("price"))
            print("Number of Guests:", listing.get("accommodates"))

    except ValueError:
        print("\nPlease enter a valid whole number for guests.")

    except PyMongoError:
        print("\nUnable to retrieve listings :( Please try again.")


def main():
    while True:
        print("\n~~~~~~ WELCOME TO THE AIRBNB EXPLORER ~~~~~~\n")
        print("1. View listings")
        print("2. Add a listing")
        print("3. Update a listing")
        print("4. Delete a listing")
        print("5. Search by country")
        print("6. Search by city")
        print("7. Search by preferences (city, property type, and guests)")
        print("8. Exit")

        choice = input("\nPlease enter your choice: ")

        if choice == "8":
            print("Thank you & goodbye!")
            break
        elif choice == "1":
            view_listings()
        elif choice == "2":
            add_listing()
        elif choice == "3":
            update_listing()
        elif choice == "4":
            delete_listing()
        elif choice == "5":
            search_by_country()
        elif choice == "6":
            search_by_city()
        elif choice == "7":
            search_by_preferences()
        else:
            print("Invalid choice, please try again and choose 1-8.")

        #give the user time to read the output before displaying the menu again
        time.sleep(2)

if __name__ == "__main__":
    main()
