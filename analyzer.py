
import pandas as pd
import numpy as np

def analyze_data(df):
    analysis = {}

    analysis["rows"] = len(df)
    analysis["columns"] = len(df.columns)
    analysis["missing"] = int(df.isnull().sum().sum())
    analysis["duplicates"] = int(df.duplicated().sum())

    analysis["column_types"] = {
        col: str(dtype)
        for col, dtype in df.dtypes.items()
    }

    analysis["missing_by_column"] = (
        df.isnull().sum().to_dict()
    )

    analysis["numeric_summary"] = (
        df.describe().round(2)
    )

    return analysis


def recommend_charts(df):
    recommendations = []

    numeric_cols = df.select_dtypes(
        include=np.number
    ).columns.tolist()

    categorical_cols = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    date_cols = df.select_dtypes(
        include=["datetime"]
    ).columns.tolist()

    if categorical_cols and numeric_cols:
        recommendations.append({
            "type": "Bar Chart",
            "x": categorical_cols[0],
            "y": numeric_cols[0],
            "reason": "Compare numeric values across categories."
        })

    if numeric_cols:
        recommendations.append({
            "type": "Histogram",
            "x": numeric_cols[0],
            "y": None,
            "reason": "Understand the distribution of numeric data."
        })

    if len(numeric_cols) >= 2:
        recommendations.append({
            "type": "Scatter Plot",
            "x": numeric_cols[0],
            "y": numeric_cols[1],
            "reason": "Explore relationships between two numeric columns."
        })

    if categorical_cols:
        recommendations.append({
            "type": "Pie Chart",
            "x": categorical_cols[0],
            "y": None,
            "reason": "Explore the distribution of categories."
        })

    if date_cols and numeric_cols:
        recommendations.append({
            "type": "Line Chart",
            "x": date_cols[0],
            "y": numeric_cols[0],
            "reason": "Analyze changes over time."
        })

    if len(recommendations) == 0:
        recommendations.append({
            "type": "Histogram",
            "x": df.columns[0],
            "y": None,
            "reason": "Explore the distribution of the first column."
        })

    return recommendations
