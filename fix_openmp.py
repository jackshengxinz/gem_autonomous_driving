"""
Fix for OpenMP duplicate library error.
Run this before your camera test scripts.
"""

import os

# Set environment variable to allow duplicate OpenMP libraries
# This is safe for inference (not recommended for training)
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

print("OpenMP duplicate library fix applied!")
print("You can now import your libraries without the error.")
print("\nNote: This is set for the current session only.")


