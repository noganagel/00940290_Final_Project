from typing import NamedTuple
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut

class Coords(NamedTuple):
    lat: float
    lon: float


def convert_to_lonlat(address):
    """Converts to a location based on longitude and latitude"""
    geolocator = Nominatim(user_agent="Technion_lab_project")
    try:
        location = geolocator.geocode(f"{address}, London")
        if not location: 
            print("address not found")
            raise ValueError('address not found')
        return Coords(lat=location.latitude, lon=location.longitude)
    except GeocoderTimedOut:
        raise Exception("Geocoding service timed out")
    



