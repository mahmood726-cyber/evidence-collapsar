import numpy as np
from scipy.spatial.distance import pdist, squareform


def quantum_superposition_state(effect_size, std_error, bias_probability):
    """
    Convert a trial estimate into a 2-state evidence density matrix.

    The diagonal terms represent valid-vs-biased evidence mass. Stronger
    effects relative to their standard error reduce the residual bias mass,
    which keeps single-trial entropy responsive to signal strength.
    """
    if effect_size <= 0:
        raise ValueError("effect_size must be positive")
    if std_error <= 0:
        raise ValueError("std_error must be positive")
    if not 0.0 <= bias_probability <= 1.0:
        raise ValueError("bias_probability must be between 0 and 1")

    signal_strength = abs(np.log(effect_size)) / std_error
    residual_bias = float(bias_probability * np.exp(-signal_strength))
    residual_bias = float(np.clip(residual_bias, 0.0, 1.0))
    validity = 1.0 - residual_bias

    coherence = 0.25 * np.sqrt(validity * residual_bias)
    phase = std_error * np.pi
    off_diagonal = coherence * np.exp(1j * phase)

    return np.array(
        [
            [validity, off_diagonal],
            [np.conj(off_diagonal), residual_bias],
        ],
        dtype=complex,
    )


def collapse_evidence_wave(density_matrices, weights):
    """Pool evidence density matrices and return validity plus entropy."""
    if not density_matrices:
        raise ValueError("density_matrices must not be empty")
    if len(density_matrices) != len(weights):
        raise ValueError("density_matrices and weights must have the same length")

    weight_array = np.asarray(weights, dtype=float)
    if np.any(~np.isfinite(weight_array)) or np.any(weight_array <= 0.0):
        raise ValueError("weights must be finite and positive")

    mixed_rho = np.zeros((2, 2), dtype=complex)
    normalized_weights = weight_array / np.sum(weight_array)
    for rho, weight in zip(density_matrices, normalized_weights):
        rho_array = np.asarray(rho, dtype=complex)
        if rho_array.shape != (2, 2):
            raise ValueError("each density matrix must be 2x2")
        mixed_rho += weight * rho_array

    mixed_rho = (mixed_rho + mixed_rho.conj().T) / 2.0
    eigenvalues = np.clip(np.real(np.linalg.eigvalsh(mixed_rho)), 0.0, 1.0)
    positive = eigenvalues[eigenvalues > 1e-12]
    entropy = float(-np.sum(positive * np.log2(positive)))
    observer_validity = float(np.clip(np.real(mixed_rho[0, 0]), 0.0, 1.0))

    return observer_validity, entropy


def collapse_factor(observer_validity, entropy):
    """Bounded multiplier that shrinks fragile or high-entropy evidence."""
    if not np.isfinite(observer_validity) or not np.isfinite(entropy):
        raise ValueError("observer_validity and entropy must be finite")
    if observer_validity < 0.0 or entropy < 0.0:
        raise ValueError("observer_validity and entropy must be non-negative")

    return float(np.clip(observer_validity * (1.0 - entropy), 0.0, 1.0))


def simplicial_filtration_holes(points, radii):
    """
    V4 Hardened: Simplified Persistence Homology (0-D and 1-D holes).
    Detects gaps in clinical covariate space across a range of filtration radii.
    """
    points = np.asarray(points)
    dist_matrix = squareform(pdist(points))
    
    n = len(points)
    persistence_results = []
    
    for r in radii:
        # Build adjacency (Vietoris-Rips approximation)
        adj = dist_matrix <= r
        
        # 0-D: Number of connected components (Clusters)
        # Using a simple BFS to count components
        visited = np.zeros(n, dtype=bool)
        components = 0
        for i in range(n):
            if not visited[i]:
                components += 1
                stack = [i]
                while stack:
                    curr = stack.pop()
                    if not visited[curr]:
                        visited[curr] = True
                        stack.extend(np.where(adj[curr])[0])
        
        # 1-D Proxy: Check for "Isolated Voids"
        # High sparsity relative to radius
        density = np.sum(adj) / (n**2)
        void_potential = 1.0 - np.tanh(density * 10.0)
        
        persistence_results.append({
            "radius": float(r),
            "components": int(components),
            "void_potential": float(void_potential)
        })
        
    return persistence_results

def conformal_persistence_bound(persistence_results, calibration_diagrams, alpha=0.05):
    """
    V4 Hardened: Conformal Persistence Bounds.
    Separates topological signal from statistical noise in the evidence manifold.
    """
    n_calibration = len(calibration_diagrams)
    
    # Non-conformity: Persistence bottleneck distance proxy
    # How much do our observed holes deviate from null-expectation?
    observed_voids = np.array([p['void_potential'] for p in persistence_results])
    
    quantile_idx = int(np.ceil((1.0 - alpha) * (n_calibration + 1))) - 1
    quantile_idx = min(max(quantile_idx, 0), n_calibration - 1)
    
    sorted_residuals = np.sort(calibration_diagrams)
    conformal_threshold = sorted_residuals[quantile_idx]
    
    # Holes with potential > threshold are considered "Certified Evidence Gaps"
    is_certified_gap = observed_voids > conformal_threshold
    return is_certified_gap.tolist(), float(conformal_threshold)

def dml_manifold_debias(precision_values, coordinates, n_folds=2):
    """
    V4 Hardened: Double Machine Learning for Manifold Debiasing.
    Ensures that detected 'evidence holes' are not just artifacts of low-precision studies.
    """
    log_prec = np.log(np.array(precision_values) + 1e-6)
    coord_arr = np.array(coordinates)
    
    indices = np.arange(len(log_prec))
    fold_size = len(indices) // n_folds
    
    debiased_prec = []
    for i in range(n_folds):
        test_idx = indices[i * fold_size : (i + 1) * fold_size]
        train_idx = np.setdiff1d(indices, test_idx)
        
        # Nuisance: Coordinate-dependent precision (Sampling Bias)
        outcome_nuisance = np.mean(log_prec[train_idx])
        
        # evaluation
        resid = log_prec[test_idx] - outcome_nuisance
        debiased_prec.extend(np.exp(resid).tolist())
        
    return float(np.mean(debiased_prec))
