import sys
import os
import json

import importlib
from pyspark.ml import Transformer
from pyspark.ml.linalg import Vectors, VectorUDT
from pyspark.ml.param import Param, Params
from pyspark.ml.param.shared import HasInputCols, HasOutputCol
from pyspark.ml.util import DefaultParamsWritable, DefaultParamsReadable
from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType, MapType, StringType
import osmnx as ox
from modules import attractions
importlib.reload(attractions)
from modules.attractions import get_attractions
from modules.location import Coords
import modules.config as config

class NearbyAttractionsTransformer(Transformer, HasInputCols, HasOutputCol, DefaultParamsWritable, DefaultParamsReadable):
    # Define Params as class attributes
    radius = Param(Params._dummy(), "radius", "Search radius in meters")
    tags = Param(Params._dummy(), "tags", "Dictionary of OSM tags to search for")
    
    def __init__(self, inputCols=['long_double', 'lat_double'], 
                 outputCol='attractions_count_vector', radius=200, tags=None):
        super(NearbyAttractionsTransformer, self).__init__()
        import modules.config as config
        import json
        
        # Parse tags from JSON string
        tags_dict = json.loads(config.tags)
        
        # Set the Param values using the setter methods
        self._setDefault(radius=200)
        self._setDefault(tags=tags_dict)
        self._set(inputCols=inputCols, outputCol=outputCol)
        
        if radius is not None:
            self._set(radius=radius)
        if tags is not None:
            self._set(tags=tags)
        self._set(inputCols=inputCols, outputCol=outputCol)
    
    def _transform(self, df):
        # localizing the variable in order to save the model
        local_radius = self.getOrDefault(self.radius)
        local_tags = self.getOrDefault(self.tags)
        
        # If local_tags is a string (JSON), parse it
        if isinstance(local_tags, str):
            import json
            local_tags = json.loads(local_tags)
            
        local_categories = [val for sublist in local_tags.values() for val in sublist]
        vector_size = len(local_categories)

        def calculate_nearby_count(lon, lat):
            # 3. Imports inside the logic for worker safety
            import osmnx as ox
            from pyspark.ml.linalg import Vectors
            from modules.attractions import get_attractions
            from modules.location import Coords

            if lon is None or lat is None:
                return Vectors.dense([0.0] * vector_size)
            
            try:
                coords = Coords(lon=lon, lat=lat)
                # We use the local variables passed into the closure
                att_df = get_attractions(coords, local_radius, local_tags)
                
                if att_df.empty:
                    return Vectors.dense([0.0] * vector_size)

                counts = att_df['category'].value_counts().to_dict()
                vector_values = [float(counts.get(cat, 0)) for cat in local_categories]
                return Vectors.dense(vector_values)
            except Exception:
                return Vectors.dense([0.0] * vector_size)        

        vector_udf = F.udf(
            lambda lon, lat: calculate_nearby_count(lon, lat),
            VectorUDT()
        )

        lon_col, lat_col = self.getInputCols()

        return df.withColumn(
            self.getOutputCol(),
            vector_udf(F.col(lon_col), F.col(lat_col))
        )
        
        
    
    