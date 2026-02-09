
# Core Simulation Logic
# Runs algorithms with multiple seeds and aggregates results.

import numpy as np
from typing import Dict, List
from src.config import SimulationConfig
from src.algorithms import FedAvg, FedProx, SCAFFOLD, DPFedAvg, PQFL6G

class SimulationEngine:
    """Engine to simulate Federated Learning training processes with Error Bars."""
    
    def __init__(self, config: SimulationConfig):
        self.config = config
        
    def _init_algorithms(self) -> Dict:
        return {
            "Vanilla FedAvg": FedAvg(self.config),
            "FedProx": FedProx(self.config),
            "SCAFFOLD": SCAFFOLD(self.config),
            "DP-FedAvg": DPFedAvg(self.config),
            "PQ-FL6G": PQFL6G(self.config)
        }
        
    def run_simulation(self, active_algos: List[str] = None) -> Dict:
        """Runs the simulation multiple times (NUM_SEEDS) and aggregates results."""
        
        # Structure: results[algo_name][metric] = { 'mean': [], 'std': [] }
        final_results = {}
        
        # Temporary storage: raw_data[algo_name][metric] = [ [seed1_round1, ...], [seed2_round1, ...] ]
        # Actually easier: raw_data[algo_name][metric][round_idx] = [val_seed1, val_seed2, ...]
        
        rounds = list(range(1, self.config.NUM_ROUNDS + 1))
        metrics_to_track = ['accuracy', 'f1', 'auc', 'mae']
        
        # Initialize storage
        temp_algos = self._init_algorithms()
        target_names = active_algos if active_algos else list(temp_algos.keys())
        
        raw_storage = {
            algo: {
                metric: [[] for _ in rounds] for metric in metrics_to_track
            } for algo in target_names
        }
        
        print(f"Running simulation with {self.config.NUM_SEEDS} seeds for Error Bars...")
        
        for seed in range(self.config.NUM_SEEDS):
            print(f"  > Executing Seed {seed+1}/{self.config.NUM_SEEDS}...")
            np.random.seed(self.config.seed + seed)
            
            # Re-init algorithms for each seed to reset state if needed
            current_algos = self._init_algorithms()
            
            for name in target_names:
                algo = current_algos[name]
                for r_idx, r in enumerate(rounds):
                    metrics = algo.run_round(r)
                    
                    # Store
                    for m in metrics_to_track:
                        raw_storage[name][m][r_idx].append(metrics[m])

        # Aggregate Results (Mean + Std)
        print("Aggregating statistics...")
        for name in target_names:
            final_results[name] = {"rounds": rounds}
            for m in metrics_to_track:
                data_matrix = np.array(raw_storage[name][m]) # Shape: (rounds, seeds)
                mean_curve = np.mean(data_matrix, axis=1).tolist()
                std_curve = np.std(data_matrix, axis=1).tolist()
                
                final_results[name][m] = {
                    "mean": mean_curve,
                    "std": std_curve
                }
                
        return final_results

    def extract_radar_metrics(self) -> Dict:
        """Extracts static metrics from algorithm instances (based on a single check)."""
        # For radar, we use constant properties defined in the classes.
        # We instantiate one set to read props.
        algos = self._init_algorithms()
        
        labels = ['Test Accuracy', 'Privacy Security', 'Robustness', 'Comm. Efficiency', 'Client Comp. Speed']
        data = {}
        
        for name, algo in algos.items():
            metrics = algo.get_metrics()
            
            # Run one dummy round to get target acc estimate for radar scaling
            # Scale: 90% -> 9.0
            peak_req = algo.run_round(200)
            acc_score = peak_req['accuracy'] / 10.0
            
            data[name] = [
                round(acc_score, 1),
                metrics['privacy'],
                metrics['robustness'],
                metrics['comm_efficiency'],
                metrics['comp_efficiency']
            ]
            
        return {
            "labels": labels,
            "data": data
        }
