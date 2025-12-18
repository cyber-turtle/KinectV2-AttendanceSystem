#!/usr/bin/env python3
"""
Capacity Testing Tool for Multi-Camera Classroom System
Tests maximum face detection capacity and performance limits
"""

import cv2
import numpy as np
import face_recognition
import time
import threading
from datetime import datetime
import json
import os

class CapacityTester:
    """Test system capacity for face detection"""
    
    def __init__(self):
        self.results = {}
        
    def create_test_image_with_faces(self, num_faces, image_size=(1920, 1080)):
        """Create a test image with multiple faces"""
        print(f"🎭 Creating test image with {num_faces} faces...")
        
        # Create base image
        test_image = np.zeros((image_size[1], image_size[0], 3), dtype=np.uint8)
        test_image.fill(50)  # Dark gray background
        
        # Load sample face images if available
        face_images = []
        face_dir = "images/student_faces"
        
        if os.path.exists(face_dir):
            for student_folder in os.listdir(face_dir):
                folder_path = os.path.join(face_dir, student_folder)
                if os.path.isdir(folder_path):
                    for image_file in os.listdir(folder_path):
                        if image_file.lower().endswith(('.jpg', '.jpeg', '.png')):
                            image_path = os.path.join(folder_path, image_file)
                            face_img = cv2.imread(image_path)
                            if face_img is not None:
                                face_images.append(face_img)
                                if len(face_images) >= 10:  # Limit to 10 different faces
                                    break
                    if len(face_images) >= 10:
                        break
        
        if not face_images:
            print("⚠️ No face images found, creating synthetic faces")
            return self.create_synthetic_face_image(num_faces, image_size)
        
        # Calculate grid layout
        cols = int(np.ceil(np.sqrt(num_faces)))
        rows = int(np.ceil(num_faces / cols))
        
        face_width = image_size[0] // cols
        face_height = image_size[1] // rows
        
        # Place faces in grid
        face_count = 0
        for row in range(rows):
            for col in range(cols):
                if face_count >= num_faces:
                    break
                    
                # Get a face image (cycle through available faces)
                face_img = face_images[face_count % len(face_images)]
                
                # Resize face to fit grid
                face_resized = cv2.resize(face_img, (face_width-20, face_height-20))
                
                # Calculate position
                x = col * face_width + 10
                y = row * face_height + 10
                
                # Place face in test image
                h, w = face_resized.shape[:2]
                if y + h <= image_size[1] and x + w <= image_size[0]:
                    test_image[y:y+h, x:x+w] = face_resized
                
                face_count += 1
                
            if face_count >= num_faces:
                break
        
        return test_image
    
    def create_synthetic_face_image(self, num_faces, image_size=(1920, 1080)):
        """Create synthetic face-like patterns for testing"""
        test_image = np.zeros((image_size[1], image_size[0], 3), dtype=np.uint8)
        test_image.fill(50)
        
        # Calculate grid
        cols = int(np.ceil(np.sqrt(num_faces)))
        rows = int(np.ceil(num_faces / cols))
        
        face_width = image_size[0] // cols
        face_height = image_size[1] // rows
        
        face_count = 0
        for row in range(rows):
            for col in range(cols):
                if face_count >= num_faces:
                    break
                    
                # Create synthetic face-like pattern
                x = col * face_width + 20
                y = row * face_height + 20
                w = face_width - 40
                h = face_height - 40
                
                # Draw face-like oval
                center = (x + w//2, y + h//2)
                axes = (w//2, h//2)
                cv2.ellipse(test_image, center, axes, 0, 0, 360, (200, 180, 160), -1)
                
                # Add eyes
                eye_y = y + h//3
                cv2.circle(test_image, (x + w//3, eye_y), 8, (50, 50, 50), -1)
                cv2.circle(test_image, (x + 2*w//3, eye_y), 8, (50, 50, 50), -1)
                
                # Add mouth
                mouth_y = y + 2*h//3
                cv2.ellipse(test_image, (x + w//2, mouth_y), (w//6, h//8), 0, 0, 180, (100, 50, 50), 2)
                
                face_count += 1
                
        return test_image
    
    def test_face_detection_capacity(self, max_faces=50):
        """Test face detection with increasing number of faces"""
        print("🔍 Testing Face Detection Capacity...")
        
        results = {}
        
        # Test with increasing number of faces
        test_counts = [1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50]
        test_counts = [count for count in test_counts if count <= max_faces]
        
        for face_count in test_counts:
            print(f"\n📊 Testing with {face_count} faces...")
            
            # Create test image
            test_image = self.create_test_image_with_faces(face_count)
            
            # Test detection performance
            detection_times = []
            encoding_times = []
            detected_faces = []
            
            # Run multiple tests for average
            for test_run in range(3):
                # Face detection timing
                start_time = time.time()
                face_locations = face_recognition.face_locations(test_image, model="hog")
                detection_time = time.time() - start_time
                detection_times.append(detection_time)
                
                # Face encoding timing
                start_time = time.time()
                if face_locations:
                    encodings = face_recognition.face_encodings(test_image, face_locations, num_jitters=1)
                    encoding_time = time.time() - start_time
                else:
                    encoding_time = 0
                    encodings = []
                encoding_times.append(encoding_time)
                
                detected_faces.append(len(face_locations))
                
                print(f"  Run {test_run+1}: {len(face_locations)} faces detected, "
                      f"{detection_time*1000:.1f}ms detection, {encoding_time*1000:.1f}ms encoding")
            
            # Calculate averages
            avg_detection_time = sum(detection_times) / len(detection_times)
            avg_encoding_time = sum(encoding_times) / len(encoding_times)
            avg_detected = sum(detected_faces) / len(detected_faces)
            total_time = avg_detection_time + avg_encoding_time
            
            results[face_count] = {
                'target_faces': face_count,
                'detected_faces': avg_detected,
                'detection_accuracy': avg_detected / face_count if face_count > 0 else 0,
                'detection_time_ms': avg_detection_time * 1000,
                'encoding_time_ms': avg_encoding_time * 1000,
                'total_time_ms': total_time * 1000,
                'fps_theoretical': 1.0 / total_time if total_time > 0 else 0,
                'performance_score': avg_detected / total_time if total_time > 0 else 0
            }
            
            print(f"  📊 Results: {avg_detected:.1f} faces detected ({avg_detected/face_count:.1%} accuracy)")
            print(f"     ⏱️ Total time: {total_time*1000:.1f}ms ({1.0/total_time:.1f} FPS)")
            
            # Stop if performance degrades significantly
            if total_time > 1.0:  # More than 1 second per frame
                print(f"  ⚠️ Performance limit reached at {face_count} faces")
                break
        
        return results
    
    def test_multi_camera_simulation(self, cameras=3, faces_per_camera=20):
        """Simulate multi-camera performance"""
        print(f"\n🎥 Testing Multi-Camera Simulation ({cameras} cameras, {faces_per_camera} faces each)...")
        
        # Create test images for each camera
        test_images = []
        for camera_id in range(cameras):
            test_image = self.create_test_image_with_faces(faces_per_camera)
            test_images.append(test_image)
        
        # Test sequential processing (current implementation)
        print("📊 Sequential Processing Test:")
        start_time = time.time()
        total_detected = 0
        
        for camera_id, test_image in enumerate(test_images):
            face_locations = face_recognition.face_locations(test_image, model="hog")
            if face_locations:
                encodings = face_recognition.face_encodings(test_image, face_locations, num_jitters=1)
            total_detected += len(face_locations)
            print(f"  Camera {camera_id+1}: {len(face_locations)} faces")
        
        sequential_time = time.time() - start_time
        sequential_fps = cameras / sequential_time if sequential_time > 0 else 0
        
        print(f"  Total: {total_detected} faces in {sequential_time*1000:.1f}ms")
        print(f"  System FPS: {sequential_fps:.1f} (all cameras)")
        
        # Test parallel processing simulation
        print("\n📊 Parallel Processing Simulation:")
        
        def process_camera(camera_id, test_image, results):
            start = time.time()
            face_locations = face_recognition.face_locations(test_image, model="hog")
            if face_locations:
                encodings = face_recognition.face_encodings(test_image, face_locations, num_jitters=1)
            processing_time = time.time() - start
            results[camera_id] = {
                'faces': len(face_locations),
                'time': processing_time
            }
        
        # Simulate parallel processing
        parallel_results = {}
        threads = []
        
        start_time = time.time()
        for camera_id, test_image in enumerate(test_images):
            thread = threading.Thread(
                target=process_camera, 
                args=(camera_id, test_image, parallel_results)
            )
            threads.append(thread)
            thread.start()
        
        # Wait for all threads
        for thread in threads:
            thread.join()
        
        parallel_time = time.time() - start_time
        parallel_fps = cameras / parallel_time if parallel_time > 0 else 0
        
        total_parallel_detected = sum(result['faces'] for result in parallel_results.values())
        
        print(f"  Total: {total_parallel_detected} faces in {parallel_time*1000:.1f}ms")
        print(f"  System FPS: {parallel_fps:.1f} (all cameras)")
        print(f"  Speedup: {sequential_time/parallel_time:.1f}x")
        
        return {
            'sequential': {
                'total_faces': total_detected,
                'total_time_ms': sequential_time * 1000,
                'system_fps': sequential_fps
            },
            'parallel': {
                'total_faces': total_parallel_detected,
                'total_time_ms': parallel_time * 1000,
                'system_fps': parallel_fps,
                'speedup': sequential_time / parallel_time if parallel_time > 0 else 0
            }
        }
    
    def generate_capacity_report(self, detection_results, multi_camera_results):
        """Generate comprehensive capacity report"""
        print("\n" + "="*80)
        print("📊 SYSTEM CAPACITY ANALYSIS REPORT")
        print("="*80)
        
        # Find optimal performance point
        best_performance = max(detection_results.items(), 
                             key=lambda x: x[1]['performance_score'])
        
        optimal_faces = best_performance[0]
        optimal_data = best_performance[1]
        
        print(f"\n🎯 OPTIMAL PERFORMANCE:")
        print(f"   Max Faces per Camera: {optimal_faces}")
        print(f"   Detection Accuracy: {optimal_data['detection_accuracy']:.1%}")
        print(f"   Processing Time: {optimal_data['total_time_ms']:.1f}ms")
        print(f"   Theoretical FPS: {optimal_data['fps_theoretical']:.1f}")
        
        # Find maximum capacity
        max_faces = max(detection_results.keys())
        max_data = detection_results[max_faces]
        
        print(f"\n🚀 MAXIMUM CAPACITY:")
        print(f"   Max Faces Tested: {max_faces}")
        print(f"   Detection Accuracy: {max_data['detection_accuracy']:.1%}")
        print(f"   Processing Time: {max_data['total_time_ms']:.1f}ms")
        print(f"   Theoretical FPS: {max_data['fps_theoretical']:.1f}")
        
        # Multi-camera analysis
        if multi_camera_results:
            seq = multi_camera_results['sequential']
            par = multi_camera_results['parallel']
            
            print(f"\n🎥 MULTI-CAMERA PERFORMANCE:")
            print(f"   Sequential Processing: {seq['system_fps']:.1f} FPS")
            print(f"   Parallel Processing: {par['system_fps']:.1f} FPS")
            print(f"   Parallel Speedup: {par['speedup']:.1f}x")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")
        
        if optimal_faces >= 20:
            print("   ✅ System can handle 20+ students per camera")
        else:
            print(f"   ⚠️ Recommended max: {optimal_faces} students per camera")
            
        if optimal_data['fps_theoretical'] >= 15:
            print("   ✅ System maintains good FPS performance")
        else:
            print("   ⚠️ Consider optimizing for better FPS")
            
        if multi_camera_results and multi_camera_results['parallel']['speedup'] > 2:
            print("   ✅ Parallel processing provides significant speedup")
            print("   💡 Consider implementing parallel camera processing")
        
        # Save detailed report
        report = {
            'timestamp': datetime.now().isoformat(),
            'optimal_performance': {
                'faces_per_camera': optimal_faces,
                'accuracy': optimal_data['detection_accuracy'],
                'fps': optimal_data['fps_theoretical']
            },
            'maximum_capacity': {
                'max_faces': max_faces,
                'accuracy': max_data['detection_accuracy'],
                'fps': max_data['fps_theoretical']
            },
            'detailed_results': detection_results,
            'multi_camera_results': multi_camera_results
        }
        
        report_file = f"capacity_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
            
        print(f"\n📄 Detailed report saved to: {report_file}")
        
        return report
    
    def run_full_capacity_test(self):
        """Run complete capacity testing suite"""
        print("🚀 Starting Full Capacity Test Suite")
        print("="*60)
        
        # Test 1: Face Detection Capacity
        detection_results = self.test_face_detection_capacity(max_faces=50)
        
        # Test 2: Multi-Camera Simulation
        multi_camera_results = self.test_multi_camera_simulation(cameras=3, faces_per_camera=20)
        
        # Test 3: Generate Report
        report = self.generate_capacity_report(detection_results, multi_camera_results)
        
        return report


def main():
    """Main function to run capacity tests"""
    tester = CapacityTester()
    report = tester.run_full_capacity_test()
    
    # Print summary
    optimal = report['optimal_performance']
    print(f"\n🎉 SUMMARY: Your system can optimally handle {optimal['faces_per_camera']} faces per camera")
    print(f"   with {optimal['accuracy']:.1%} accuracy at {optimal['fps']:.1f} FPS")
    
    return report


if __name__ == "__main__":
    main()
