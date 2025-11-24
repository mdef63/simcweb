"""
Simulation models for SimulationCraft Web Interface
"""
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class SimulationConfig:
    """
    Configuration for a simulation run
    """
    fight_style: str = "Patchwerk"
    iterations: str = "5000"
    target_error: str = "0.2"
    custom_options: str = ""

    def to_options_string(self) -> str:
        """Convert to SimulationCraft options string"""
        options = f"fight_style={self.fight_style} iterations={self.iterations} target_error={self.target_error}"
        if self.custom_options:
            options += f" {self.custom_options}"
        return options


@dataclass
class DPSData:
    """
    DPS data from simulation results
    """
    mean: float
    min: float
    max: float


@dataclass
class SimulationResult:
    """
    Results from a single simulation
    """
    dps: DPSData
    talents: str = ""

    @classmethod
    def from_dict(cls, data: Dict, talents: str = "") -> 'SimulationResult':
        """Create from dictionary data"""
        dps_data = DPSData(
            mean=data.get('mean', 0),
            min=data.get('min', 0),
            max=data.get('max', 0)
        )
        return cls(dps=dps_data, talents=talents)


@dataclass
class ComparisonResult:
    """
    Results from multiple simulations comparison
    """
    summary: Dict[str, str]
    results: List[Dict]
