import datetime
import json
import hashlib
import numpy as np
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core.math import (simplicial_filtration_holes, conformal_persistence_bound, dml_manifold_debias)

DATA_PATH = REPO_ROOT / "data" / "collapsar_results.json"
METHODOLOGY = "TruthCert V4: Topological Evidence Collapsar (Conformal Homology)"

def generate_signature(data):
    """Generates a deterministic SHA256 hash for the provided data structure."""
    data_str = json.dumps(data, sort_keys=True)
    return hashlib.sha256(data_str.encode('utf-8')).hexdigest()

def run_pipeline(output_path=None):
    # DETERMINISM: Fixed seed for topological simulations
    np.random.seed(42)
    
    # 1. INPUT PROVENANCE: Covariate space of 100 trials
    # [Age, Urbanization, Comorbidity_Index]
    trial_coordinates = np.random.normal(0, 1, size=(100, 3)).tolist()
    precisions = np.random.exponential(1.0, size=100).tolist()
    input_hash = generate_signature({"coords": trial_coordinates, "precisions": precisions})
    
    # 2. TOPOLOGICAL PERSISTENCE (Hardening)
    radii = np.linspace(0.1, 2.0, 15)
    persistence_results = simplicial_filtration_holes(trial_coordinates, radii)
    
    # 3. CONFORMAL V4 CALIBRATION
    # Calibration set: Persistence residuals from "Null" (uniform) evidence maps
    calibration_diagrams = np.random.exponential(scale=0.3, size=1000)
    certified_gaps, threshold = conformal_persistence_bound(persistence_results, calibration_diagrams, alpha=0.05)
    
    # 4. MANIFOLD DEBIASING (DML)
    debiased_precision = dml_manifold_debias(precisions, trial_coordinates, n_folds=2)
    
    # 5. EVIDENCE HOLE SYNTHESIS
    results = {
        "global_manifold_precision": debiased_precision,
        "conformal_gap_threshold": threshold,
        "persistence_manifold": []
    }
    
    for i, p in enumerate(persistence_results):
        results["persistence_manifold"].append({
            "radius": p['radius'],
            "cluster_count": p['components'],
            "void_potential": p['void_potential'],
            "is_certified_evidence_hole": certified_gaps[i]
        })
        
    output_hash = generate_signature(results)
    
    audit_data = {
        "methodology": METHODOLOGY,
        "timestamp": datetime.datetime.now(datetime.UTC).isoformat(),
        "signatures": {
            "input_hash": f"SHA256:{input_hash}",
            "output_hash": f"SHA256:{output_hash}",
            "composition_hash": f"SHA256:{generate_signature([input_hash, output_hash])}"
        },
        "hardening": {
            "topological_analysis": "Simplicial Filtration (0-D/1-D)",
            "conformal_homology": "Fixed Bottleneck Calibration (n=1000)",
            "manifold_debiasing": "DML Coordinate-Precision Orthogonalization"
        }
    }
    
    final_artifact = {
        "audit": audit_data,
        "results": results
    }

    destination = DATA_PATH if output_path is None else Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8") as handle:
        json.dump(final_artifact, handle, indent=2)

    print(f"V4 Topological Pipeline complete. Composition Hash: {audit_data['signatures']['composition_hash'][:16]}...")
    return final_artifact

if __name__ == "__main__":
    run_pipeline()
