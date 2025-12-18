
# Configuration file for Biometric Attendance System
# Auto-generated and updated by Production Control Center
# Last updated: 2025-06-21

# Depth sensing configuration (in millimeters)
# Valid depth range for human faces - helps detect spoofing attempts
depth_range_mm = (500, 3000)

# IR reflectance threshold for liveness detection
# Higher values are more restrictive
ir_reflectance_threshold = 1000

# Micro-movement detection parameters
# Detects natural human micro-movements to prevent static image spoofing
micro_movement_jitter_px = 2.0
micro_movement_window_sec = 3.0

# Face recognition confidence threshold
# Higher values require more confident matches
confidence_threshold = 0.85

# Late arrival threshold in minutes
# Students arriving within this time are marked as on-time
late_threshold_minutes = 15
