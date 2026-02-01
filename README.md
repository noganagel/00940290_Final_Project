# 00940290_Final_Project
Final project for the Data Collection &amp; Management Lab course

# **🏠 Airbnb Price Prediction Project**

This project provides an end-to-end machine learning solution for predicting Airbnb nightly rates in London. It leverages **Apache Spark** for data processing and **MLflow** for model management, culminating in an interactive pricing application.

## **🚀 The Main App**

The centerpiece of this project is the **Airbnb Pricing App.ipynb**.

This notebook provides an interactive interface where users can:

* **Input Property Details:** Set address, number of bedrooms, bathrooms, and guest capacity.  
* **Select Amenities:** Choose from a list of the top 50 amenities (e.g., Wifi, Kitchen, Smoke alarm).  
* **Get Instant Predictions:** Receive a nightly rate recommendation based on a Gradient Boosted Trees (GBT) regression model.  
* **Explore Surroundings:** View an interactive list of nearby attractions (museums, pubs, parks) pulled in real-time via OpenStreetMap (OSMNX).

## **⚙️ Requirements & Environment**

**Important: This project is designed to run in a Databricks environment.** It utilizes Databricks Widgets for the UI and DBFS (Databricks File System) for persistent model storage.

The notebooks can be found in [https://adb-983293358114278.18.azuredatabricks.net/editor/notebooks/3630736412863138](https://adb-983293358114278.18.azuredatabricks.net/editor/notebooks/3630736412863138), where a model was already built and saved.

To activate the application, Run all the cells and scroll down to the button of the notebook. Then you can change the parameters at the top (Amenities, Bedrooms, etc.) and see the price change accordingly.

**To create a new DataBricks workspace, follow these instructions:**

### **1\. Databricks Workspace**

To run the notebooks, you must import this repository into a Databricks Workspace.

### **2\. Cluster Configuration**

The notebooks are tested on **Databricks Runtime 14.3 LTS** or higher (includes Spark 3.5.0, Scala 2.12).

### **3\. Library Dependencies**

The notebooks include cells to install the necessary Python libraries automatically. The key dependencies are:

* geopy: For geocoding addresses to coordinates.  
* osmnx: For retrieving spatial data and nearby attractions.  
* mlflow: For model loading and tracking.  
* scipy: Specific version handling for compatibility with spatial libraries.

### **4\. Model Generation**

Run cells 1-7 in the notebook Model training and evaluation.

Copy the run\_id from the output of cell \#7, and paste it as the value of run\_id in the first code cell in **Airbnb Pricing App.ipynb**

Continue as instructed above in running this notebook.

---

## **📂 Project Structure**

| File | Description |
| :---- | :---- |
| **Airbnb Pricing App.ipynb** | **Primary Entry Point.** The interactive UI for price prediction. |
| Model training and evaluation.ipynb | The pipeline for data cleaning, feature engineering, and model training. |
| modules/transformers.py | Contains PySpark ML stages for data transformation and the GBT model definition. |
| modules/location\_transformer.py | A custom Spark Transformer that calculates nearby attraction counts. |
| modules/attractions.py | Logic for querying OpenStreetMap data based on coordinates. |
| modules/location.py | Geocoding utilities to convert addresses to Latitude/Longitude. |
| modules/evaluators.py | Visualization tools for residuals and error metrics. |
| modules/EDA.py | Pre-fit and Post-fit exploratory data analysis tools. |
| modules/data\_loader.py | Handles secure data loading from Azure Blob Storage. |

---

## **🛠️ Troubleshooting & Common Issues**

### **1\. Updating the run\_id**

Since MLflow models are tied to specific experiment runs, the app needs to know which "run" to pull the model from.

* **Symptoms:** RESOURCE\_DOES\_NOT\_EXIST or PATH\_NOT\_FOUND errors when loading the model.  
* **Solution:** After running the Model training and evaluation notebook, copy the **Run ID** from the output. Update the run\_id variable in the Airbnb Pricing App notebook.

### **2\. File Path Mismatches (file: vs dbfs:)**

* **Spark Models:** Must be loaded using dbfs:/ paths to ensure all worker nodes can access the data.  
* **Local Artifacts:** Python-based files (like model\_params.json) are accessed via the local filesystem (/dbfs/ or context.artifacts).

### **3\. OSMNX & Scipy Version Conflicts**

Installing osmnx can sometimes trigger a version mismatch with scipy in Databricks.

* **Solution:** The notebooks include a %pip install \--force-reinstall \--no-deps scipy command to ensure compatibility.

---

## **📈 Model Methodology**

The model utilizes a **Gradient Boosted Trees (GBT)** regressor. The feature engineering pipeline includes:

* **Spatial Clustering:** Uses KMeans to group properties by geographical proximity.  
* **Amenity Vectorization:** One-hot encoding and frequency counts of property amenities.  
* **External Data:** Incorporates "attraction density" as a feature, calculating the number of leisure and tourism spots within a 200m radius using OSMNX.
