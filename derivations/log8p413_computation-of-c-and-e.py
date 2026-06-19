import math

# Compute constants
A = 8 / 136.4
B = 0.413
D = 0.18 * (1 / 32)
E = (math.log(D / 0.18, 2)) * A + B 

# Calculate C with high precision
C = (A / math.log(2)) * (1 / D)

# Print results with 12 decimal places
print(f"Constants:")
print(f"A ≈ {A:.12f}")
print(f"D ≈ {D:.12f}")
print(f"E ≈ {E:.12f}")
print("\n")
print(f"Calculated C with high precision:")
print(f"C ≈ {C:.12f}")