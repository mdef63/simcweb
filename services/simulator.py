"""
Simulation service for SimulationCraft Web Interface
"""
import os
import json
import subprocess
import tempfile
import logging
import time
import threading
from typing import Dict, Any
from config import SIMC_PATH, DEFAULT_TIMEOUT, MAX_TIMEOUT, MAX_FILE_SIZE
from models.simulation import SimulationConfig, SimulationResult, DPSData

logger = logging.getLogger(__name__)


class SimulationProgress:
    """Track simulation progress"""

    def __init__(self):
        self.current = 0
        self.total = 100
        self.message = "Starting simulation..."
        self.lock = threading.Lock()

    def update(self, current: int, message: str = ""):
        with self.lock:
            self.current = current
            if message:
                self.message = message

    def get_progress(self) -> Dict[str, Any]:
        with self.lock:
            return {
                'current': self.current,
                'total': self.total,
                'message': self.message,
                'percentage': int((self.current / self.total) * 100)
            }


class Simulator:
    """
    Service for running SimulationCraft simulations
    """

    def __init__(self):
        """Initialize simulator with validation"""
        if not os.path.exists(SIMC_PATH):
            raise FileNotFoundError(f"SimulationCraft not found at {SIMC_PATH}")
        self.active_simulations = {}

    def run_simulation(self, character_data: str, config: SimulationConfig,
                      simulation_id: str = None) -> SimulationResult:
        """
        Run a single simulation

        Args:
            character_data (str): Character data to simulate
            config (SimulationConfig): Simulation configuration
            simulation_id (str): Optional simulation ID for progress tracking

        Returns:
            SimulationResult: Simulation results

        Raises:
            Exception: If simulation fails
        """
        try:
            # Build options string
            options = config.to_options_string()

            # Parse timeout from options or use default
            timeout = self._parse_timeout(config.custom_options)

            # Create temporary files
            with tempfile.NamedTemporaryFile(mode='w', suffix='.simc', delete=False, encoding='utf-8') as input_file:
                input_file.write(character_data)
                input_filename = input_file.name

            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as output_file:
                output_filename = output_file.name

            # Prepare command
            cmd = [
                SIMC_PATH,
                input_filename,
                f'json={output_filename}'
            ]

            # Add options (but remove timeout since we handle it differently)
            option_list = [opt for opt in options.split() if not opt.startswith('timeout=')]
            cmd.extend(option_list)

            logger.info(f"Running simulation with timeout: {timeout}s")
            logger.info(f"Command: {' '.join(cmd)}")

            # Run simulation
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=timeout,
                cwd=os.path.dirname(SIMC_PATH),
                encoding='utf-8'
            )

            # Clean up input file
            os.unlink(input_filename)

            # Check for errors
            if result.returncode != 0:
                error_output = result.stderr.strip() or result.stdout.strip()
                if not error_output:
                    error_output = 'Simulation failed with no output'
                logger.error(f"Simulation error: {error_output}")
                os.unlink(output_filename)
                raise Exception(error_output)

            # Read results
            try:
                if not os.path.exists(output_filename):
                    raise Exception('Simulation produced no output file')

                with open(output_filename, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if not content:
                        raise Exception('Simulation produced empty results')
                    sim_data = json.loads(content)
            except json.JSONDecodeError as e:
                raise Exception(f'Invalid JSON output: {str(e)}')
            except Exception as e:
                raise Exception(f'Error reading results: {str(e)}')
            finally:
                # Clean up output file
                if os.path.exists(output_filename):
                    os.unlink(output_filename)

            # Extract DPS
            if 'sim' in sim_data and 'players' in sim_data['sim'] and len(sim_data['sim']['players']) > 0:
                player = sim_data['sim']['players'][0]
                if 'collected_data' in player and 'dps' in player['collected_data']:
                    dps_data = player['collected_data']['dps']
                    return SimulationResult(
                        dps=DPSData(
                            mean=round(dps_data.get('mean', 0), 2),
                            min=round(dps_data.get('min', 0), 2),
                            max=round(dps_data.get('max', 0), 2)
                        )
                    )

            raise Exception('Could not extract DPS data')

        except subprocess.TimeoutExpired:
            logger.error("Simulation timeout expired")
            raise Exception(f'Simulation timed out after {timeout} seconds')
        except Exception as e:
            logger.error(f"Unexpected error in single simulation: {str(e)}")
            raise Exception(f'Unexpected error: {str(e)}')

    def _parse_timeout(self, custom_options: str) -> int:
        """
        Parse timeout from custom options

        Args:
            custom_options (str): Custom options string

        Returns:
            int: Timeout in seconds
        """
        timeout = DEFAULT_TIMEOUT
        if custom_options:
            # Look for timeout parameter in options
            for opt in custom_options.split():
                if opt.startswith('timeout='):
                    try:
                        timeout = min(int(opt.split('=')[1]), MAX_TIMEOUT)
                    except ValueError:
                        pass
                    break
        return timeout

    def validate_character_data(self, character_data: str) -> bool:
        """
        Validate character data size

        Args:
            character_data (str): Character data to validate

        Returns:
            bool: True if valid
        """
        return len(character_data) <= MAX_FILE_SIZE
