import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from pyspark.sql import functions as F
import plotly.express as px
import numpy as np

class PreFitEDA():
    def __init__(self, df):
        self.df = df.limit(5000).toPandas()
        self.df['price'] = self.df['price'].pipe(pd.to_numeric)
        self.df['amenity_array'] = self.df['amenities'].fillna('').str.replace(r'[{} "\[\]]', '', regex=True).str.split(',')

    def plot_price_distribution(self):
        """Visualizes the distribution of listing prices."""
        # Convert to pandas for plotting
        pdf = self.df[["price"]]
        plt.figure(figsize=(10, 6))
        sns.histplot(pdf["price"], bins=50, kde=True, palette='viridis')
        plt.title("London Listing Price Distribution")
        plt.xlabel("Price")
        plt.ylabel("Frequency")
        plt.show()

    def plot_amenity_frequency(self, top_n=20):
        """
        Uses the pre-processed 'amenity_array' from __init__ 
        to plot the most common amenities.
        """
        counts = (
            self.df['amenity_array']
            .explode()
            .str.strip() # Extra safety in case of stray spaces
            .value_counts()
            .replace('', np.nan) # Ensure empty strings aren't counted
            .dropna()
            .head(top_n)
        )

        # 2. Plotting
        plt.figure(figsize=(12, 8))
        sns.barplot(x=counts.values, y=counts.index, hue=counts.index, palette='plasma')
        
        plt.title(f'Top {top_n} Most Common Amenities in Sample', fontsize=15)
        plt.xlabel('Number of Listings', fontsize=12)
        plt.ylabel('Amenity', fontsize=12)
        plt.grid(axis='x', linestyle='--', alpha=0.6)
        plt.tight_layout()
        plt.show()

    def price_boxplot(self):
        """Visualizes the distribution of listing prices."""
        # Convert to pandas for plotting
        pdf = self.df[["price"]]
        plt.figure(figsize=(10, 6))
        sns.boxplot(y="price", data=pdf, hue='price', palette = 'inferno')
        plt.title("London Listing Price Distribution")
        plt.xlabel("Price")
        plt.ylabel("Frequency")
        plt.show()

    def most_expensive(self, n=10):
        top_listings = self.df.sort_values(by='price', ascending=False).head(n)
        cols_to_show = ['name', 'description', 'price']
        # top_listings.display()
        return top_listings



class PostFitEDA():
    def __init__(self, df):
        self.df = df

    def plot_coordinate_clusters(self, sample_size=5000):
        """Plots lat/long points colored by their KMeans geo_cluster."""
        # Convert to pandas for plotting
        pdf = self.df.select("coordinates", "geo_cluster").limit(sample_size).toPandas()
        pdf['lat_double'] = pdf['coordinates'].apply(lambda x: x[0])
        pdf['long_double'] = pdf['coordinates'].apply(lambda x: x[1])
        plt.figure(figsize=(10, 8))
        sns.scatterplot(
            data=pdf, x="long_double", y="lat_double", 
            hue="geo_cluster", palette="viridis", s=10, alpha=0.6
        )
        plt.title("London Listing Clusters (Spatial Distribution)")
        plt.xlabel("Longitude")
        plt.ylabel("Latitude")
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', ncol=2)
        plt.show()

    def plot_amenity_frequency(self, top_n=20):
        """Visualizes how common the top amenities are across London."""
        # Logic to explode and count amenities
        amenity_counts = self.df.select(F.explode("amenity_array").alias("amenity")) \
                        .groupBy("amenity").count() \
                        .orderBy(F.desc("count")).limit(top_n).toPandas()
        
        plt.figure(figsize=(12, 6))
        sns.barplot(x="count", y="amenity", data=amenity_counts, palette="magma")
        plt.title(f"Top {top_n} Most Frequent Amenities")
        plt.show()

    def plot_price_distribution_comparison(self, sample_size=5000):
        """Visualizes the distribution of listing prices."""
        # Convert to pandas for plotting
        pdf = self.df.select("actual_price", "predicted_price").limit(sample_size).toPandas()
        
        plt.figure(figsize=(10, 6))
        sns.histplot(pdf["actual_price"], bins=50, kde=True, alpha=0.7, color='green', label = "Actual Price")
        sns.histplot(pdf["predicted_price"], bins=50, kde=True, alpha=0.7, color='red', label = "Predicted Price")
        plt.legend()
        plt.title("Distribution of predicted and actual Listing Prices")
        plt.xlabel("Price")

    def plot_kde_comparison(self, sample_size=5000):
        pdf = self.df.select("actual_price", "predicted_price").filter("actual_price < 2000").limit(sample_size).toPandas()
        plt.figure(figsize=(10, 6))
        sns.kdeplot(data=pdf["actual_price"], color="green", fill=True, label="Actual")
        sns.kdeplot(data=pdf["predicted_price"], color="red", fill=True, label="Predicted")
        plt.legend()
        plt.show()

    def plot_price_distribution_comparison_2(self, sample_size=5000):

        # Limit the search range to avoid extreme outliers that squash the graph
        pdf = self.df.select("actual_price", "predicted_price") \
                     .filter("actual_price < 2000") \
                     .limit(sample_size).toPandas()
        
        plt.figure(figsize=(12, 6))
        
        # We use stat="density" so the AREA of both shapes is equal (1.0)
        # We use element="step" or multiple="layer" to see them clearly
        sns.histplot(pdf, x="actual_price", color="green", label="Actual", 
                     kde=True, element="step", stat="density", alpha=0.3)
        sns.histplot(pdf, x="predicted_price", color="red", label="Predicted", 
                     kde=True, element="step", stat="density", alpha=0.3)
        
        plt.legend()
        plt.title("Normalized Price Distribution: Actual vs. Predicted")
        plt.xlabel("Price ($)")
        plt.ylabel("Density")
        plt.show()

    def plot_interactive_map(self, sample_size=3000):
        pdf = self.df.select("property_id","coordinates", "geo_cluster", "actual_price").limit(sample_size).toPandas()
        pdf['lat_double'] = pdf['coordinates'].apply(lambda x: x[0])
        pdf['long_double'] = pdf['coordinates'].apply(lambda x: x[1])
        plt.figure(figsize=(10, 8))
        
        fig = px.scatter_mapbox(
            pdf, lat="lat_double", lon="long_double", 
            color="geo_cluster", size="actual_price",
            color_continuous_scale=px.colors.cyclical.HSV, 
            size_max=10,
            opacity=0.6,
            hover_data={"property_id": True,
                        "actual_price": ":.2f",
                        "geo_cluster": True,
                        "lat_double": False,
                        "long_double": False},
            zoom=10,
            mapbox_style="carto-positron",
            title="Interactive London Airbnb Clusters"
        )
        
        fig.show()












