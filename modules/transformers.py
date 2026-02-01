from pyspark.ml.feature import SQLTransformer, CountVectorizerModel, VectorAssembler, StandardScaler, Imputer, OneHotEncoder
from pyspark.ml.clustering import KMeans
from pyspark.ml.regression import RandomForestRegressor
from modules.config import AMENITY_SCHEMA, TOP_50_AMENITIES
from pyspark.sql import functions as F
from pyspark.ml.regression import GBTRegressor
from modules import location_transformer


def get_cleaner_stage():
    unified_sql = f"""
        SELECT *, 

        CAST(price AS DOUBLE) as raw_price,
        LOG1P(CAST(price AS DOUBLE)) as label,
        
        CAST(lat AS DOUBLE) as lat_double,
        CAST(long AS DOUBLE) as long_double,

        flatten(transform(filter(from_json(amenities, '{AMENITY_SCHEMA}'), x -> x.group_name != 'Not included'), g -> transform(g.items, i -> i.name))) AS amenity_array,
        cast(regexp_extract(details, '(\\\\d+)\\\\s*bedroom', 1) as INT) as num_bedrooms,
        cast(regexp_extract(details, '(\\\\d+)\\\\s*bed', 1) as INT) as num_beds,
        cast(regexp_extract(details, '(\\\\d+)\\\\s*bath', 1) as INT) as num_bathrooms
        
        FROM __THIS__
    """
    return SQLTransformer(statement=unified_sql)

def get_location_stages():
    coordinatesAssembler = VectorAssembler(
        inputCols=['lat_double', 'long_double'],
        outputCol='coordinates',
        handleInvalid='skip'
    )

    coordinatesScaler = StandardScaler(
        inputCol='coordinates',
        outputCol='scaled_coordinates', 
        withStd=True, 
        withMean=True
    )
    #train kmeans
    locationKmeans = KMeans(
        featuresCol='scaled_coordinates',
        predictionCol='geo_cluster',
        k=40,
        seed=42
    )

    clusterEncoder = OneHotEncoder(
        inputCols=['geo_cluster'],
        outputCols=['geo_cluster_vec']
    )

    locTransformer = location_transformer.NearbyAttractionsTransformer(
        inputCols=['long_double', 'lat_double'],
        outputCol='attraction_count_vector'
    )

    return [coordinatesAssembler,
            coordinatesScaler,
            locationKmeans,
            clusterEncoder,
            locTransformer]
    

def get_amenity_stages():
    amenityIndexer = CountVectorizerModel.from_vocabulary(
        vocabulary=TOP_50_AMENITIES,
        inputCol="amenity_array", 
        outputCol="amenity_features"
    )

    detailImputer = Imputer(
        inputCols=['num_bedrooms', 'num_beds', 'num_bathrooms'],
        outputCols=['num_bedrooms_imputed', 'num_beds_imputed', 'num_bathrooms_imputed']
    ).setStrategy("median")

    featureAssembler = VectorAssembler(
        inputCols=[
            'num_bedrooms_imputed', 'num_beds_imputed', 'num_bathrooms_imputed',
            'amenity_features',
            'geo_cluster_vec', 
            'attraction_count_vector',
            'coordinates'
        ],
        outputCol='features'
    )

    finalSelection = SQLTransformer(
        statement="""
            SELECT
                raw_price,
                label,
                features,
                property_id,
                geo_cluster,
                coordinates,
                amenity_array
            FROM __THIS__                       
        """
    )
    return [amenityIndexer,
            detailImputer,
            featureAssembler,
            finalSelection]
    
def get_model(max_iter=100, depth=5):
    return GBTRegressor(
        featuresCol="features",
        labelCol="label",
        maxIter=max_iter,      
        maxDepth=depth,        
        stepSize=0.1,          
        seed=42
    )

def get_post_selection():
    statement="""
        SELECT
            property_id,
            raw_price,
            EXPM1(label) as actual_price,
            EXPM1(prediction) as predicted_price,
            geo_cluster,
            coordinates,
            amenity_array
        FROM __THIS__
    """
    return SQLTransformer(statement=statement)

def filter_outliers(df, column="price", percentile=0.95):
    """
    Removes the top 1% of listings to prevent model tilting.
    """
    df_numeric = df.withColumn("price_numeric", F.col(column).cast("double"))
    threshold = df_numeric.filter(F.col("price_numeric").isNotNull()) \
                          .stat.approxQuantile("price_numeric", [percentile], 0.01)[0]
    
    return df.filter(F.col(column).cast("double") < threshold)













