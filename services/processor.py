"""
Data processing service for SimulationCraft Web Interface
"""
from typing import Dict, List, Any
from models.simulation import ComparisonResult


class DataProcessor:
    """
    Service for processing simulation results and preparing data for display
    """

    @staticmethod
    def process_comparison_results(results: List[Dict], fight_style: str,
                                   iterations: str, target_error: str) -> ComparisonResult:
        """
        Process data for user-friendly output

        Args:
            results (List[Dict]): Raw simulation results
            fight_style (str): Fight style used
            iterations (str): Number of iterations
            target_error (str): Target error percentage

        Returns:
            ComparisonResult: Processed comparison results
        """
        processed_data = {
            'summary': {
                'fight_style': fight_style,
                'iterations': "{:,}".format(int(iterations)),
                'target_error': f"{float(target_error) * 100}%",
            },
            'results': results
        }

        return ComparisonResult(
            summary=processed_data['summary'],
            results=processed_data['results']
        )

    @staticmethod
    def format_number(number: float, decimal_places: int = 2) -> str:
        """
        Format number with proper decimal places and locale

        Args:
            number (float): Number to format
            decimal_places (int): Number of decimal places

        Returns:
            str: Formatted number string
        """
        return f"{number:.{decimal_places}f}"
