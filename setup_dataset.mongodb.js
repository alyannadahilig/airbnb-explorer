const source = db.getSiblingDB("sample_airbnb");

source.listingsAndReviews.aggregate([
  {
    $out: {
      db: "airbnb_explorer",
      coll: "listings"
    }
  }
]);

