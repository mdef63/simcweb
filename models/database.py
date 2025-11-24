"""
Database models for SimulationCraft Web Interface
"""
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional


class Database:
    """SQLite database interface"""

    def __init__(self, db_path: str = 'simc_history.db'):
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create simulations table
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS simulations
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           timestamp
                           DATETIME
                           DEFAULT
                           CURRENT_TIMESTAMP,
                           character_name
                           TEXT,
                           class_name
                           TEXT,
                           spec
                           TEXT,
                           fight_style
                           TEXT,
                           iterations
                           INTEGER,
                           target_error
                           REAL,
                           results
                           TEXT,
                           character_data
                           TEXT
                       )
                       ''')

        conn.commit()
        conn.close()

    def save_simulation(self, character_name: str, class_name: str, spec: str,
                        fight_style: str, iterations: int, target_error: float,
                        results: List[Dict], character_data: str) -> int:
        """Save simulation results to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
                       INSERT INTO simulations
                       (character_name, class_name, spec, fight_style, iterations, target_error, results,
                        character_data)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                       ''', (
                           character_name,
                           class_name,
                           spec,
                           fight_style,
                           iterations,
                           target_error,
                           json.dumps(results),
                           character_data
                       ))

        simulation_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return simulation_id

    def get_simulations(self, limit: int = 50) -> List[Dict]:
        """Get recent simulations"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
                       SELECT id, timestamp, character_name, class_name, spec, fight_style, iterations, target_error, results
                       FROM simulations
                       ORDER BY timestamp DESC
                           LIMIT ?
                       ''', (limit,))

        rows = cursor.fetchall()
        conn.close()

        simulations = []
        for row in rows:
            simulations.append({
                'id': row[0],
                'timestamp': row[1],
                'character_name': row[2],
                'class_name': row[3],
                'spec': row[4],
                'fight_style': row[5],
                'iterations': row[6],
                'target_error': row[7],
                'results': json.loads(row[8]) if row[8] else []
            })

        return simulations

    def get_simulation(self, simulation_id: int) -> Optional[Dict]:
        """Get specific simulation by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
                       SELECT id, timestamp, character_name, class_name, spec, fight_style, iterations, target_error, results, character_data
                       FROM simulations
                       WHERE id = ?
                       ''', (simulation_id,))

        row = cursor.fetchone()
        conn.close()

        if row:
            return {
                'id': row[0],
                'timestamp': row[1],
                'character_name': row[2],
                'class_name': row[3],
                'spec': row[4],
                'fight_style': row[5],
                'iterations': row[6],
                'target_error': row[7],
                'results': json.loads(row[8]) if row[8] else [],
                'character_data': row[9]
            }

        return None

    def delete_simulation(self, simulation_id: int) -> bool:
        """Delete simulation by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('DELETE FROM simulations WHERE id = ?', (simulation_id,))
        deleted = cursor.rowcount > 0

        conn.commit()
        conn.close()

        return deleted
