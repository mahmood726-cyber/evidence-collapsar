import numpy as np

def quantum_superposition_state(effect_size, std_error, bias_probability):
    """
    Converts a trial into a 2-level quantum state (qubit).
    State |psi> = cos(theta)|Valid> + sin(theta)e^(i*phi)|Biased>
    """
    # Amplitude of being 'Valid' vs 'Biased'
    theta = np.arcsin(np.sqrt(bias_probability))
    
    # Phase shift based on uncertainty (std error)
    phi = std_error * np.pi 
    
    valid_amp = np.cos(theta)
    biased_amp = np.sin(theta) * np.exp(1j * phi)
    
    # State vector
    state = np.array([valid_amp, biased_amp])
    
    # Density matrix rho = |psi><psi|
    rho = np.outer(state, np.conj(state))
    return rho

def collapse_evidence_wave(density_matrices, weights):
    """
    Pools trials via Quantum Trace and computes the final collapsed state.
    """
    # Normalize weights
    w = np.array(weights) / np.sum(weights)
    
    # Mixed density matrix (The 'Meta-Analysis' state)
    mixed_rho = np.zeros((2, 2), dtype=complex)
    for i, rho in enumerate(density_matrices):
        mixed_rho += w[i] * rho
        
    # Von Neumann Entropy of the mixed state: S = -Tr(rho ln rho)
    eigenvalues = np.linalg.eigvalsh(mixed_rho)
    eigenvalues = np.real(eigenvalues) # should be real and positive
    eigenvalues = eigenvalues[eigenvalues > 1e-10]
    entropy = -np.sum(eigenvalues * np.log2(eigenvalues))
    
    # The 'Collapsed' validity probability (Trace of the |Valid><Valid| observable)
    observer_validity = np.real(mixed_rho[0, 0])
    
    return observer_validity, entropy
