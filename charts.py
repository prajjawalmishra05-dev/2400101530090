
import plotly.express as px

def create_chart(df, chart_type, x, y=None):

    if chart_type == "Bar Chart":
        return px.bar(
            df, x=x, y=y,
            title=f"{y} by {x}"
        )

    elif chart_type == "Line Chart":
        return px.line(
            df, x=x, y=y,
            title=f"{y} over time"
        )

    elif chart_type == "Scatter Plot":
        return px.scatter(
            df, x=x, y=y,
            title=f"{x} vs {y}"
        )

    elif chart_type == "Pie Chart":
        pie_data = df[x].value_counts().reset_index()
        pie_data.columns = [x, "Count"]

        return px.pie(
            pie_data,
            names=x,
            values="Count",
            title=f"Distribution of {x}"
        )

    elif chart_type == "Histogram":
        return px.histogram(
            df, x=x,
            title=f"Distribution of {x}"
        )

    return None
