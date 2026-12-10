"""camera.py: how far away is a marker, from where it appears in the image?

A pinhole camera: a point X to the side and Z ahead lands at pixel u = cx + fx * X / Z.
fx (the focal length, in pixels) and cx (the image centre) are the camera's intrinsics:
calibration measures them. Our marker is a 10 cm square, so its width in pixels tells us Z.

  python3 camera.py
"""
import numpy as np

FX, CX = 600.0, 320.0          # intrinsics of a 640 x 480 camera (from calibration)
SIZE = 0.10                    # the marker is 10 cm wide


def pixel(X, Z, fx=FX):
    """Where a point X metres to the right and Z metres ahead lands in the image."""
    return CX + fx * X / Z


# the marker really is 1.20 m ahead and 0.25 m to the right
Z, X = 1.20, 0.25
left, right = pixel(X - SIZE / 2, Z), pixel(X + SIZE / 2, Z)
print(f'marker corners at u = {left:.1f} and {right:.1f} px: {right - left:.1f} px wide')

width = right - left                   # what we measure in the image
Z_est = FX * SIZE / width              # from u = cx + fx * X / Z, for both corners
X_est = ((left + right) / 2 - CX) * Z_est / FX
print(f'so the marker is {Z_est:.3f} m ahead, {X_est:.3f} m to the right')

Z_1px = FX * SIZE / (width - 1)
print(f'1 px too narrow: {Z_1px:.3f} m ahead ({100 * (Z_1px - Z):+.1f} cm)')
Z_fx = FX * 1.05 * SIZE / width
print(f'fx 5% wrong (no calibration): {Z_fx:.3f} m ahead ({100 * (Z_fx - Z):+.1f} cm)')
