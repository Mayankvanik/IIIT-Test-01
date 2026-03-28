import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Optional

def auto_select_chart_type(df: pd.DataFrame) -> Optional[str]:
    """
    Heuristics to determine if a chart should be rendered and what type.
    """
    if df is None or df.empty or len(df.columns) < 2:
        return None
        
    num_cols = df.select_dtypes(include='number').columns.tolist()
    cat_cols = df.select_dtypes(exclude='number').columns.tolist()
    
    if len(df) > 100:
        # Too many rows to reliably bar chart, maybe line or scatter
        if len(num_cols) >= 2:
            return "scatter"
        if len(num_cols) == 1 and len(cat_cols) >= 1:
            return "line"
        
    if len(cat_cols) >= 1 and len(num_cols) >= 1:
        if len(df) <= 10:
            # For 1 to 10 rows, pie or bar
            if df[num_cols[0]].min() >= 0:
                # If everything is positive, a pie chart makes sense but bar is safer
                return "bar" 
        return "bar"
        
    if len(num_cols) >= 2:
        return "scatter"
        
    return None

def render_chart(df: pd.DataFrame, chart_type: str = None) -> Optional[go.Figure]:
    """
    Given a dataframe, automatically infer columns and render a plot.
    """
    if df is None or df.empty:
        return None
        
    if not chart_type:
        chart_type = auto_select_chart_type(df)
        
    if not chart_type:
        return None
        
    try:
        # Infer best columns
        num_cols = df.select_dtypes(include='number').columns.tolist()
        cat_cols = df.select_dtypes(exclude='number').columns.tolist()
        
        # Default choices prioritizing categorical on X
        x_col = cat_cols[0] if cat_cols else num_cols[0] if num_cols else df.columns[0]
        y_col = num_cols[0] if num_cols and x_col != num_cols[0] else num_cols[1] if len(num_cols) > 1 else df.columns[1]
        
        if chart_type == "bar":
            fig = px.bar(df, x=x_col, y=y_col, title=f"{y_col} by {x_col}")
            return fig
        elif chart_type == "line":
            fig = px.line(df, x=x_col, y=y_col, title=f"{y_col} over {x_col}")
            return fig
        elif chart_type == "pie":
            fig = px.pie(df, names=x_col, values=y_col, title=f"{y_col} share by {x_col}")
            return fig
        elif chart_type == "scatter":
            fig = px.scatter(df, x=x_col, y=y_col, title=f"Scatter {y_col} vs {x_col}")
            return fig
            
    except Exception as e:
        print(f"Chart render error: {e}")
        
    return None
