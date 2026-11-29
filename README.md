# Airbnb Explorer

## Application Description

This Airbnb Explorer is a console-based application that allows users to explore and manage Airbnb listings. Users can view existing listings, add their own, update listing information, and remove listings from the database. They can also narrow down their search based on their desired country, city, property type, and number of guests.

Since I'll be traveling for the holidays, I thought the Airbnb dataset was a fitting choice for my final project. I wanted to develop an application that resembled how someone would search for accommodations based on their travel preferences while also building on what I learned from our previous MongoDB labs.

## Technologies Used

- **Python:** Programming language used to develop the console-based application.
- **PyMongo:** MongoDB driver used to establish a connection to the database and perform CRUD and filtering operations.
- **MongoDB Atlas:** Cloud-based database deployment used to store and manage Airbnb listings.
- **python-dotenv:** Used to load the MongoDB connection string without directly including credentials in the source code.
- **Certifi:** Used to establish a secure connection to MongoDB Atlas.

## Database Information

- **Deployment:** MongoDB Atlas
- **Database:** `airbnb_explorer`
- **Collection:** `listings`
- **Dataset Source:** MongoDB's Airbnb sample dataset (`sample_airbnb.listingsAndReviews`)

Similar to our previous MongoDB lab, I utilized MongoDB Atlas and the MongoDB extension in VS Code to work with my dataset. I copied the original Airbnb dataset into my own database and collection using an aggregation pipeline with the `$out` operator. This allowed me to perform CRUD operations without making any changes to the original sample dataset.

## Document Structure

Here is an example of a listing created through my application:

```json
{
    "_id": "10682459",
    "name": "Retro San Francisco Loft",
    "address": {
        "country": "United States",
        "market": "San Francisco"
    },
    "property_type": "Loft",
    "price": 125.0,
    "accommodates": 3
}
```

- `_id`: A unique string ID assigned to each listing.
- `name`: The name of the listing.
- `address`: A nested document containing the country and market (city).
- `property_type`: The type of accommodation.
- `price`: The price per night.
- `accommodates`: The maximum number of guests allowed.

The original Airbnb dataset contains a lot more information, but I chose to work with fields that I felt were most relevant when looking for accommodations. I also made sure that newly created listings followed the same ID format as the original dataset.

## Installation and Setup

### 1. Install the Required Dependencies

Make sure Python 3 is installed on your computer. Open the project folder in VS Code and run the following command in the terminal to install the packages used in my application:

```bash
python3 -m pip install -r requirements.txt
```

### 2. Set Up MongoDB Atlas

- Log into MongoDB Atlas and create a cluster or use an existing one.
- Load the MongoDB sample datasets if they haven't been loaded already.
- Make sure you have a database user set up and that your IP address is allowed under Network Access.
- Connect to your cluster through the MongoDB extension in VS Code, similar to what we did in our previous MongoDB lab.

### 3. Copy the Airbnb Dataset

Open a MongoDB Playground in VS Code and run the following code:

```javascript
const source = db.getSiblingDB("sample_airbnb");

source.listingsAndReviews.aggregate([
    {
        $out: {
            db: "airbnb_explorer",
            coll: "listings"
        }
    }
]);
```

This creates a copy of the original Airbnb dataset under `airbnb_explorer.listings`. I did this so that any changes made through my application would not affect the original sample dataset.

This only needs to be done once, as running it again will replace the existing listings collection.

### 4. Configure the Database Connection

Create a `.env` file in the same folder as `main.py` and add your MongoDB Atlas connection string:

```text
MONGO_URI=mongodb+srv://<username>:<password>@<cluster-url>/
```

Replace the placeholders with your own database credentials and cluster information. I chose to store my connection string in a separate `.env` file so that my credentials would not be directly included in my source code or submission.

### 5. Run the Application

Once everything is set up, run the following command in the terminal:

```bash
python3 main.py
```

If the connection to MongoDB Atlas is successful, the main menu will be displayed. From there, users can enter a number from 1-8 depending on what they would like to do.

## Application Features

### Create (Add a Listing)
Users can add their own Airbnb listing by providing the required information. The application checks that the information is valid, generates a unique listing ID, and uses `insert_one()` to add the listing to the collection.

### Read (View Listings)
Users can view the first 15 listings in the collection. The application uses `find()` to retrieve the documents and displays the information relevant to each listing.

### Update (Update a Listing)
Users can update an existing listing by entering its ID. They can choose which information they want to change and leave the remaining fields blank to keep their original values. The application uses `update_one()` and the `$set` operator to apply these changes.

### Delete (Delete a Listing)
Users can remove a listing by entering its ID. Before removing it, the application asks for confirmation to prevent accidental deletion. Once confirmed, `delete_one()` is used to remove the listing from the collection.

### Filtering (Search Listings)
I implemented three different ways for users to narrow down their search:

- Search by country
- Search by city
- Search by preferences (city, property type, and number of guests)

Each search uses `find()` with the user's input as the filtering criteria. For the preferences feature, I used the `$gte` operator for guest capacity because a property that accommodates more than the requested number of guests would still be a presented option.

Each search displays up to 15 matching listings and notifies the user if no matches were found.