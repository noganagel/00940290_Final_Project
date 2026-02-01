# This module loads a list of attraction in proximity to a given location.
# These are used as an input to the pricing model, and for listing recommendation.
from modules.config import tags, relevant_columns
import osmnx as ox
import pandas as pd
import json

# Parse tags from JSON string
tags_dict = json.loads(tags)

# receives a location object of type geopy.location.Location
def get_attractions(location, radius = 200, tags = tags_dict):
    if location is None:
        raise ValueError("Location is None")
    coords = (location.lat, location.lon)
    gdf = ox.features_from_point(coords, tags = tags, dist = radius).dropna(subset = ['name'])
    return get_clean_df(gdf)

def get_clean_df(gdf):
    attraction_columns = list(tags_dict.keys())
    gdf['category'] = gdf[attraction_columns].bfill(axis=1).iloc[:,0]
    gdf['address'] = gdf['addr:housenumber'].fillna(' ') + ' ' + gdf['addr:street'].fillna(' ').str.strip()
    return gdf[relevant_columns]
