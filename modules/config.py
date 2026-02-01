TOP_50_AMENITIES = ['Smoke alarm', 'Wifi', 'Kitchen', 'Hot water', 'Carbon monoxide alarm', 'Iron', 'Essentials', 'Hair dryer', 'Hangers', 'Cooking basics', 'Bed linens', 'Dishes and silverware', 'TV', 'Washer', 'Refrigerator', 'Microwave', 'Hot water kettle', 'Toaster', 'Dedicated workspace', 'Shampoo', 'Freezer', 'Cleaning products', 'Heating', 'Shower gel', 'Dining table', 'Oven', 'Self check-in', 'Wine glasses', 'Bathtub', 'Dishwasher', 'First aid kit', 'Fire extinguisher', 'Body soap', 'Drying rack for clothing', 'Lockbox', 'Extra pillows and blankets', 'Coffee', 'Stove', 'Central heating', 'Room-darkening shades', 'Long-term stays allowed', 'Conditioner', 'Private entrance', 'Exterior security cameras on property', 'Clothing storage', 'Lock on bedroom door', 'Dryer', 'Portable fans', 'Coffee maker', 'Books and reading material']

AMENITY_SCHEMA = "array<struct<group_name:string, items:array<struct<name:string>>>>"

tags = """{
    "tourism": [
        "aquarium", "attraction", "gallery", "museum", "picnic_sit", "theme_park", "zoo"
    ],
    "leisure": [
        "playground", "resort", "park", "escape_game", "bowling_alley", "beach_resort", "nature_reserve", "miniature_golf",
        "golf_course", "stadium", "swimming_pool", "trampoline_park", "water_park"
    ],
    "amenity": [
        "swingerclub", "theatre", "nightclub", "music_venue", "events_venue", "conference_centre", "cinema", "brothel", "stripclub", "bar", "cafe", "pub", "restaurant"
    ]
}"""

relevant_columns = ['name', 'category', 'address', 'website']