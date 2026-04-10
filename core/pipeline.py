import json
import numpy as np
import datetime
import os

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.math import quantum_superposition_state, collapse_evidence_wave

def run_pipeline():
    # Simulated Cochrane Review Data (501 MLM equivalent)
    # 5 Reviews, each with multiple trials
    reviews = [
        {"id": "REV001", "name": "Statins in CHD", "trials": [
            {"name": "4S", "hr": 0.70, "se": 0.05, "rob_bias_prob": 0.10},
            {"name": "WOSCOPS", "hr": 0.69, "se": 0.06, "rob_bias_prob": 0.15},
            {"name": "CARE", "hr": 0.76, "se": 0.07, "rob_bias_prob": 0.20}
        ]},
        {"id": "REV002", "name": "Ivermectin for COVID", "trials": [
            {"name": "Trial_A", "hr": 0.20, "se": 0.15, "rob_bias_prob": 0.95},
            {"name": "Trial_B", "hr": 0.45, "se": 0.20, "rob_bias_prob": 0.85},
            {"name": "Trial_C", "hr": 0.95, "se": 0.10, "rob_bias_prob": 0.10}
        ]},
        {"id": "REV003", "name": "Aspirin Primary Prev", "trials": [
            {"name": "PHYSICIANS", "hr": 0.56, "se": 0.08, "rob_bias_prob": 0.25},
            {"name": "ASPREE", "hr": 0.96, "se": 0.05, "rob_bias_prob": 0.05},
            {"name": "ARRIVE", "hr": 1.05, "se": 0.06, "rob_bias_prob": 0.05}
        ]}
    ]
    
    results = []
    
    for rev in reviews:
        rhos = []
        weights = []
        standard_pool_num = 0
        standard_pool_den = 0
        
        for t in rev['trials']:
            # Classical Inverse Variance
            w = 1.0 / (t['se']**2)
            standard_pool_num += w * np.log(t['hr'])
            standard_pool_den += w
            
            # Quantum State
            rho = quantum_superposition_state(t['hr'], t['se'], t['rob_bias_prob'])
            rhos.append(rho)
            weights.append(w)
            
        classical_pooled_hr = np.exp(standard_pool_num / standard_pool_den)
        
        # Quantum Collapse
        observer_validity, entropy = collapse_evidence_wave(rhos, weights)
        
        # 'Collapsed' HR shifts towards 1.0 (null) based on quantum incoherence
        collapsed_hr = np.exp(np.log(classical_pooled_hr) * observer_validity)
        
        results.append({
            "review_id": rev['id'],
            "review_name": rev['name'],
            "trials_count": len(rev['trials']),
            "classical_hr": float(classical_pooled_hr),
            "quantum_collapsed_hr": float(collapsed_hr),
            "von_neumann_entropy": float(entropy),
            "observer_validity": float(observer_validity),
            "trials_data": rev['trials']
        })
        
    output = {
        "audit": {
            "methodology": "E156 Quantum Meta-Analysis (Hilbert Space State Vectors)",
            "timestamp": datetime.datetime.now().isoformat()
        },
        "data": results
    }
    
    with open('data/collapsar_results.json', 'w') as f:
        json.dump(output, f, indent=2)
    print("Evidence Collapsar pipeline complete.")

if __name__ == "__main__":
    run_pipeline()
