# Smart Biometric Attendance System - Algorithms and Formulas

## 1. Face Recognition Algorithms

### 1.1 Face Encoding Algorithm
**Library**: face_recognition (based on dlib's ResNet model)
**Method**: 128-dimensional face encoding vectors

```python
# Face encoding generation
face_encoding = face_recognition.face_encodings(image, face_locations)[0]
# Returns: 128-dimensional numpy array representing facial features
```

**Mathematical Foundation**:
- **Deep Learning Model**: ResNet-34 architecture trained on 3 million faces
- **Feature Vector**: 128-dimensional embedding space
- **Distance Metric**: Euclidean distance for face comparison

### 1.2 Face Matching Algorithm
**Distance Calculation**:
```
distance = ||encoding1 - encoding2||₂
threshold = 0.6 (default), configurable to 0.85 for higher accuracy
match = distance < threshold
```

**Confidence Score**:
```
confidence = 1 - (distance / max_distance)
where max_distance = 1.0 (theoretical maximum)
```

### 1.3 Face Detection Algorithm
**Method**: HOG (Histogram of Oriented Gradients) + Linear SVM
**Alternative**: CNN-based detection for higher accuracy

```python
# HOG-based detection (faster)
face_locations = face_recognition.face_locations(image, model="hog")

# CNN-based detection (more accurate)
face_locations = face_recognition.face_locations(image, model="cnn")
```

## 2. Liveness Detection Algorithms

### 2.1 3D Depth Validation
**Purpose**: Prevent photo/video spoofing using depth information

```python
# Depth range validation
valid_depth_range = (500, 3000)  # millimeters
def validate_depth(depth_value):
    return valid_depth_range[0] <= depth_value <= valid_depth_range[1]
```

**Algorithm**:
1. Extract depth values from face region
2. Calculate median depth: `median_depth = np.median(face_depth_region)`
3. Validate range: `is_valid = 500 <= median_depth <= 3000`

### 2.2 IR Reflectance Analysis
**Purpose**: Validate infrared signature of real skin

```python
# IR reflectance threshold
ir_threshold = 1000
def validate_ir_signature(ir_frame, face_bbox):
    face_ir = ir_frame[top:bottom, left:right]
    mean_ir = np.mean(face_ir)
    return mean_ir > ir_threshold
```

**Mathematical Model**:
- **Skin Reflectance**: Real skin reflects IR differently than photos/screens
- **Threshold**: Empirically determined value (1000) for skin detection
- **Validation**: `mean_ir_intensity > threshold`

### 2.3 Micro-Movement Detection
**Purpose**: Detect natural human micro-movements

```python
# Movement tracking parameters
jitter_threshold = 2.0  # pixels
time_window = 3.0      # seconds

def detect_micro_movement(face_positions, timestamps):
    if len(face_positions) < 2:
        return False
    
    # Calculate position variance
    positions = np.array(face_positions)
    variance = np.var(positions, axis=0)
    movement = np.sqrt(np.sum(variance))
    
    return movement > jitter_threshold
```

**Statistical Analysis**:
- **Variance Calculation**: `σ² = Σ(xi - μ)² / N`
- **Movement Magnitude**: `|movement| = √(σx² + σy²)`
- **Validation**: `movement > jitter_threshold`

### 2.4 Mask Detection Algorithm
**Method**: Convolutional Neural Network (CNN)

```python
# CNN-based mask detection
def detect_mask(face_image):
    # Preprocess image
    face_resized = cv2.resize(face_image, (224, 224))
    face_normalized = face_resized / 255.0
    face_batch = np.expand_dims(face_normalized, axis=0)
    
    # Predict using trained model
    prediction = mask_model.predict(face_batch)
    mask_probability = prediction[0][0]
    
    return mask_probability > 0.5  # 50% threshold
```

## 3. Attendance Tracking Algorithms

### 3.1 Entry/Exit Detection
**State Machine Algorithm**:

```python
# State tracking
states = ["ABSENT", "PRESENT", "EXITED"]
timeout_threshold = 5  # seconds

def update_attendance_state(student_id, detected):
    current_time = datetime.now()
    
    if detected:
        last_seen[student_id] = current_time
        if student_id not in entry_logged:
            # Mark entry
            entry_logged[student_id] = current_time
            log_entry(student_id, current_time)
    else:
        # Check for exit timeout
        if student_id in last_seen:
            time_diff = (current_time - last_seen[student_id]).seconds
            if time_diff > timeout_threshold and student_id not in exit_logged:
                exit_logged[student_id] = current_time
                log_exit(student_id, current_time)
```

### 3.2 Late Arrival Calculation
**Formula**:
```python
def calculate_late_status(entry_time, lecture_start_time):
    late_threshold = timedelta(minutes=15)  # configurable
    time_diff = entry_time - lecture_start_time
    
    if time_diff <= late_threshold:
        return "ON_TIME"
    else:
        return "LATE"
```

### 3.3 Attendance Percentage Calculation
**Formula**:
```python
def calculate_attendance_percentage(student_id, course_id):
    total_lectures = get_total_lectures(course_id)
    attended_lectures = get_attended_lectures(student_id, course_id)
    
    if total_lectures == 0:
        return 0.0
    
    percentage = (attended_lectures / total_lectures) * 100
    return round(percentage, 2)
```

## 4. Performance Optimization Algorithms

### 4.1 Face Encoding Caching
**LRU Cache Implementation**:
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_cached_encoding(image_hash):
    # Cache face encodings to avoid recomputation
    return compute_face_encoding(image_hash)
```

### 4.2 Multi-Threading for Real-Time Processing
**Thread Pool Algorithm**:
```python
import concurrent.futures

def process_frames_parallel(frames):
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(process_frame, frame) for frame in frames]
        results = [future.result() for future in futures]
    return results
```

### 4.3 Database Query Optimization
**Batch Processing**:
```python
def batch_insert_attendance(records):
    # Batch insert for better performance
    query = """
    INSERT INTO attendance (student_id, lecture_id, entry_time, status)
    VALUES (?, ?, ?, ?)
    """
    cursor.executemany(query, records)
```

## 5. Security Algorithms

### 5.1 Biometric Template Protection
**Encryption Algorithm**:
```python
import pickle
from cryptography.fernet import Fernet

def encrypt_face_encoding(encoding, key):
    fernet = Fernet(key)
    serialized = pickle.dumps(encoding)
    encrypted = fernet.encrypt(serialized)
    return encrypted

def decrypt_face_encoding(encrypted_data, key):
    fernet = Fernet(key)
    decrypted = fernet.decrypt(encrypted_data)
    encoding = pickle.loads(decrypted)
    return encoding
```

### 5.2 Anti-Spoofing Score Calculation
**Multi-Modal Fusion**:
```python
def calculate_liveness_score(depth_valid, ir_valid, movement_valid):
    weights = {
        'depth': 0.4,
        'ir': 0.3,
        'movement': 0.3
    }
    
    score = (
        weights['depth'] * depth_valid +
        weights['ir'] * ir_valid +
        weights['movement'] * movement_valid
    )
    
    return score >= 0.7  # 70% threshold for liveness
```

## 6. Statistical Analysis Formulas

### 6.1 Recognition Accuracy Metrics
```python
# Precision, Recall, F1-Score calculations
def calculate_metrics(true_positives, false_positives, false_negatives):
    precision = true_positives / (true_positives + false_positives)
    recall = true_positives / (true_positives + false_negatives)
    f1_score = 2 * (precision * recall) / (precision + recall)
    
    return precision, recall, f1_score
```

### 6.2 System Performance Metrics
```python
# Response time analysis
def calculate_performance_metrics(response_times):
    mean_time = np.mean(response_times)
    median_time = np.median(response_times)
    std_dev = np.std(response_times)
    percentile_95 = np.percentile(response_times, 95)
    
    return {
        'mean': mean_time,
        'median': median_time,
        'std_dev': std_dev,
        'p95': percentile_95
    }
```

These algorithms and formulas form the mathematical foundation of the Smart Biometric Attendance System, ensuring accurate, secure, and efficient facial recognition and attendance tracking.
