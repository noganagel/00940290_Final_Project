from pyspark.sql import SparkSession

def load_london_data(spark):
    storage_account = "lab94290"  
    container = "airbnb"
    sas_token="sp=rle&st=2025-12-24T17:37:04Z&se=2026-02-28T01:52:04Z&spr=https&sv=2024-11-04&sr=c&sig=a0lx%2BS6PuS%2FvJ9Tbt4NKdCJHLE9d1Y1D6vpE1WKFQtk%3D"
    sas_token = sas_token.lstrip('?')
    spark.conf.set(f"fs.azure.account.auth.type.{storage_account}.dfs.core.windows.net", "SAS")
    spark.conf.set(f"fs.azure.sas.token.provider.type.{storage_account}.dfs.core.windows.net", "org.apache.hadoop.fs.azurebfs.sas.FixedSASTokenProvider")
    spark.conf.set(f"fs.azure.sas.fixed.token.{storage_account}.dfs.core.windows.net", sas_token)
    path = f"abfss://{container}@{storage_account}.dfs.core.windows.net/airbnb_1_12_parquet"

    # Load and Filter
    df = spark.read.parquet(path)
    return df.filter(df['location'] == 'Greater London, England, United Kingdom')

def load_city_data(spark, city):
    storage_account = "lab94290"  
    container = "airbnb"
    sas_token="sp=rle&st=2025-12-24T17:37:04Z&se=2026-02-28T01:52:04Z&spr=https&sv=2024-11-04&sr=c&sig=a0lx%2BS6PuS%2FvJ9Tbt4NKdCJHLE9d1Y1D6vpE1WKFQtk%3D"
    sas_token = sas_token.lstrip('?')
    spark.conf.set(f"fs.azure.account.auth.type.{storage_account}.dfs.core.windows.net", "SAS")
    spark.conf.set(f"fs.azure.sas.token.provider.type.{storage_account}.dfs.core.windows.net", "org.apache.hadoop.fs.azurebfs.sas.FixedSASTokenProvider")
    spark.conf.set(f"fs.azure.sas.fixed.token.{storage_account}.dfs.core.windows.net", sas_token)
    path = f"abfss://{container}@{storage_account}.dfs.core.windows.net/airbnb_1_12_parquet"

    # Load and Filter
    df = spark.read.parquet(path)
    return df.filter(df['location'] == city)

    