from pyspark.ml.evaluation import RegressionEvaluator
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def evaluate_model(model, data, label_col="actual_price", pred_col="predicted_price"):
    evaluator = RegressionEvaluator(labelCol=label_col, predictionCol=pred_col)

    pred = model.transform(data)
    
    # Calculate metrics
    rmse = evaluator.evaluate(pred, {evaluator.metricName: "rmse"})
    r2 = evaluator.evaluate(pred, {evaluator.metricName: "r2"})
    mae = evaluator.evaluate(pred, {evaluator.metricName: "mae"})

    print(f"RMSE: {rmse:.2f}")
    print(f"MAE: {mae:.2f} (On average, we are off by ${mae:.2f})")
    print(f"R²: {r2:.2f}")

    return pred

def plot_price_distributions(predictions, limit=2000):
    # Sample and convert to Pandas for plotting
    pdf = predictions.select("actual_price", "predicted_price").limit(limit).toPandas()
    
    plt.figure(figsize=(10, 6))
    sns.kdeplot(pdf['actual_price'], label='Actual Price', fill=True, color="royalblue")
    sns.kdeplot(pdf['predicted_price'], label='Predicted Price', fill=True, color="orange")
    
    # We focus on the core price range (0 - 1500) to ignore extreme outliers
    plt.xlim(0, 1500)
    plt.title("Normalized Price Distributions (Standardized GBP)")
    plt.xlabel("Price")
    plt.ylabel("Density")
    plt.legend()
    plt.show()

def plot_importance(fitted_pipeline_model, feature_names):
    """Plots the top feature importances from the Random Forest stage."""
    # The RF model is the second to last stage (before the final SQL selection)
    rf_model = fitted_pipeline_model.stages[-2] 
    importances = rf_model.featureImportances.toArray()
    
    feat_df = pd.DataFrame({'Feature': feature_names, 'Importance': importances})
    feat_df = feat_df.sort_values(by='Importance', ascending=False).head(15)
    
    plt.figure(figsize=(10, 8))
    sns.barplot(x='Importance', y='Feature', data=feat_df, palette='viridis')
    plt.title("Top 15 Most Important Price Drivers")
    plt.show()




import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

def plot_residuals(predictions):
    
    sampled_predictions = predictions.select("actual_price", "predicted_price").sample(0.1, seed=42).toPandas()

    # 2. Calculate Residuals
    sampled_predictions['residual'] = sampled_predictions['actual_price'] - sampled_predictions['predicted_price']

    # 3. Create the Plot
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='predicted_price', y='residual', data=sampled_predictions, alpha=0.5)
    plt.axhline(0, color='red', linestyle='--')
    plt.title('Residual Plot: Actual Price vs. Error')
    plt.xlabel('Predicted Price ($)')
    plt.ylabel('Residual (Error in $)')
    plt.show()












