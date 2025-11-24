"""
Data Analysis Tool (Async) - AutoGen 0.5.7

Load, analyze, and visualize data using pandas and matplotlib.
Converted from synchronous DataAnalysisSkill to async tool format.
"""

import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from typing import Annotated, Optional
from pathlib import Path
import io
import logging

logger = logging.getLogger(__name__)


async def load_and_analyze_csv(
    file_path: Annotated[str, "Path to CSV file to load and analyze"]
) -> str:
    """
    Load CSV data into a DataFrame with basic cleaning

    Args:
        file_path: Path to CSV file

    Returns:
        Summary of loaded DataFrame with basic info

    Example:
        result = await load_and_analyze_csv("data.csv")
    """
    try:
        # Load CSV
        df = pd.read_csv(file_path)

        original_rows = len(df)
        original_cols = len(df.columns)

        # Basic cleaning
        df.dropna(how='all', inplace=True)  # Drop completely empty rows
        df.fillna(value="", inplace=True)   # Fill partial empty cells with empty string

        cleaned_rows = len(df)

        # Get column info
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        text_cols = df.select_dtypes(include=['object']).columns.tolist()

        output = (
            f"✅ Loaded and cleaned CSV: {Path(file_path).name}\n"
            f"   Original: {original_rows} rows × {original_cols} columns\n"
            f"   Cleaned: {cleaned_rows} rows (removed {original_rows - cleaned_rows} empty rows)\n"
            f"   Numeric columns ({len(numeric_cols)}): {', '.join(numeric_cols[:5])}"
            f"{'...' if len(numeric_cols) > 5 else ''}\n"
            f"   Text columns ({len(text_cols)}): {', '.join(text_cols[:5])}"
            f"{'...' if len(text_cols) > 5 else ''}"
        )

        logger.info(f"Loaded CSV with {cleaned_rows} rows and {original_cols} columns")
        return output

    except FileNotFoundError:
        return f"❌ Error: File not found: {file_path}"
    except pd.errors.EmptyDataError:
        return f"❌ Error: CSV file is empty: {file_path}"
    except Exception as e:
        logger.error(f"Error loading CSV: {e}")
        return f"❌ Error loading CSV: {str(e)}"


async def compute_column_statistics(
    file_path: Annotated[str, "Path to CSV file"],
    column: Annotated[str, "Column name to analyze"]
) -> str:
    """
    Compute basic statistics for a numerical column in a DataFrame

    Args:
        file_path: Path to CSV file
        column: Column name to analyze

    Returns:
        Statistical summary of the column

    Example:
        stats = await compute_column_statistics("data.csv", "age")
    """
    try:
        # Load CSV
        df = pd.read_csv(file_path)

        # Check if column exists
        if column not in df.columns:
            available = ', '.join(df.columns.tolist()[:10])
            return f"❌ Error: Column '{column}' not found. Available columns: {available}"

        # Check if column is numeric
        if not pd.api.types.is_numeric_dtype(df[column]):
            return f"❌ Error: Column '{column}' is not numeric (type: {df[column].dtype})"

        # Compute statistics
        stats = df[column].describe()

        output = f"📊 Statistics for column '{column}':\n"
        output += f"   Count:  {int(stats['count'])}\n"
        output += f"   Mean:   {stats['mean']:.2f}\n"
        output += f"   Std:    {stats['std']:.2f}\n"
        output += f"   Min:    {stats['min']:.2f}\n"
        output += f"   25%:    {stats['25%']:.2f}\n"
        output += f"   Median: {stats['50%']:.2f}\n"
        output += f"   75%:    {stats['75%']:.2f}\n"
        output += f"   Max:    {stats['max']:.2f}\n"

        logger.info(f"Computed statistics for column '{column}'")
        return output

    except FileNotFoundError:
        return f"❌ Error: File not found: {file_path}"
    except Exception as e:
        logger.error(f"Error computing statistics: {e}")
        return f"❌ Error: {str(e)}"


async def create_data_plot(
    file_path: Annotated[str, "Path to CSV file"],
    x_column: Annotated[str, "X-axis column name"],
    y_column: Annotated[str, "Y-axis column name"],
    output_image: Annotated[str, "Output image path"] = "plot.png",
    plot_title: Annotated[Optional[str], "Optional plot title"] = None
) -> str:
    """
    Create a line plot of two columns from CSV data

    Args:
        file_path: Path to CSV file
        x_column: X-axis column name
        y_column: Y-axis column name
        output_image: Output image path (default: "plot.png")
        plot_title: Optional plot title

    Returns:
        Success message with plot file path

    Example:
        result = await create_data_plot("data.csv", "time", "temperature", "temp_plot.png")
    """
    try:
        # Load CSV
        df = pd.read_csv(file_path)

        # Validate columns
        if x_column not in df.columns:
            return f"❌ Error: X column '{x_column}' not found in CSV"
        if y_column not in df.columns:
            return f"❌ Error: Y column '{y_column}' not found in CSV"

        # Create plot
        plt.figure(figsize=(10, 6))
        plt.plot(df[x_column], df[y_column], marker='o', linestyle='-', linewidth=2, markersize=4)

        title = plot_title or f"{y_column} vs {x_column}"
        plt.title(title, fontsize=14, fontweight='bold')
        plt.xlabel(x_column, fontsize=12)
        plt.ylabel(y_column, fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        # Save plot
        output_path = Path(output_image)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()

        file_size = output_path.stat().st_size / 1024

        logger.info(f"Created plot: {output_path}")
        return (
            f"✅ Plot created successfully\n"
            f"   File: {output_path}\n"
            f"   Size: {file_size:.1f} KB\n"
            f"   Dimensions: 10×6 inches (1500×900 px at 150 DPI)"
        )

    except FileNotFoundError:
        return f"❌ Error: File not found: {file_path}"
    except Exception as e:
        logger.error(f"Error creating plot: {e}")
        return f"❌ Error creating plot: {str(e)}"
