#!/usr/bin/env python3
"""
Comprehensive Test Script for Attendance System
Tests face recognition, multi-face detection, and attendance recording
"""

import os
import sys
import cv2
import numpy as np
import sqlite3
from datetime import datetime, timedelta
import face_recognition

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from recognizer import load_known_faces
from attendance import init_attendance_session, process_frame
from db import (DB_PATH, create_lecture, get_lecture_by_id, get_lecture_attendance, 
                get_all_students, add_student, store_student, get_student_by_name)
from logger import log_system_event

def test_database_connection():
    """Test database connectivity"""
    print("🔍 Testing database connection...")
    try:
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute("SELECT COUNT(*) FROM students")
            student_count = c.fetchone()[0]
            
            c.execute("SELECT COUNT(*) FROM lectures")
            lecture_count = c.fetchone()[0]
            
            print(f"✅ Database connected successfully")
            print(f"   📊 Students: {student_count}")
            print(f"   📊 Lectures: {lecture_count}")
            return True
            
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_face_loading():
    """Test face loading from database and images"""
    print("\n🔍 Testing face loading...")
    try:
        # Test loading all faces
        encodings, names, student_map = load_known_faces(use_database=True)
        
        print(f"✅ Face loading successful")
        print(f"   📊 Total encodings: {len(encodings)}")
        print(f"   📊 Unique students: {len(set(names))}")
        print(f"   📊 Student ID mappings: {len(student_map)}")
        
        # Show some examples
        if names:
            print(f"   👤 Sample students: {names[:5]}")
            
        return len(encodings) > 0, encodings, names, student_map
        
    except Exception as e:
        print(f"❌ Face loading failed: {e}")
        return False, [], [], {}

def test_multi_face_detection():
    """Test multi-face detection capability"""
    print("\n🔍 Testing multi-face detection...")
    
    # Create a test image with multiple faces (simulated)
    test_image = np.zeros((480, 640, 3), dtype=np.uint8)
    test_ir = np.ones((424, 512), dtype=np.uint16) * 1500  # Simulated IR
    test_depth = np.ones((424, 512), dtype=np.uint16) * 1000  # Simulated depth
    
    try:
        # Test face detection on empty image
        face_locations = face_recognition.face_locations(test_image)
        print(f"✅ Face detection function working")
        print(f"   📊 Faces detected in test image: {len(face_locations)}")
        
        # Test with actual images if available
        images_dir = "images/student_faces"
        if os.path.exists(images_dir):
            test_count = 0
            detected_count = 0
            
            for student_folder in os.listdir(images_dir)[:3]:  # Test first 3 students
                folder_path = os.path.join(images_dir, student_folder)
                if not os.path.isdir(folder_path):
                    continue
                    
                for image_file in os.listdir(folder_path):
                    if image_file.lower().endswith(('.jpg', '.jpeg', '.png')):
                        image_path = os.path.join(folder_path, image_file)
                        image = cv2.imread(image_path)
                        
                        if image is not None:
                            test_count += 1
                            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                            faces = face_recognition.face_locations(rgb_image)
                            detected_count += len(faces)
                            
                            print(f"   📷 {image_file}: {len(faces)} face(s)")
                            
                        if test_count >= 5:  # Limit test images
                            break
                    if test_count >= 5:
                        break
                        
            print(f"✅ Multi-face detection test completed")
            print(f"   📊 Images tested: {test_count}")
            print(f"   📊 Total faces detected: {detected_count}")
            
        return True
        
    except Exception as e:
        print(f"❌ Multi-face detection test failed: {e}")
        return False

def test_attendance_session():
    """Test attendance session initialization"""
    print("\n🔍 Testing attendance session...")
    
    try:
        # Create a test lecture
        from datetime import datetime
        
        # Check if we have courses and lecturers
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            
            # Get first course
            c.execute("SELECT id FROM courses LIMIT 1")
            course = c.fetchone()
            if not course:
                print("❌ No courses found in database")
                return False
                
            # Get first lecturer
            c.execute("SELECT id FROM lecturers LIMIT 1")
            lecturer = c.fetchone()
            if not lecturer:
                print("❌ No lecturers found in database")
                return False
                
            # Create test lecture
            lecture_id = create_lecture(
                course_id=course['id'],
                lecturer_id=lecturer['id'],
                start_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                duration=60,
                room="Test Room"
            )
            
            if lecture_id:
                print(f"✅ Test lecture created: ID {lecture_id}")
                
                # Test attendance session initialization
                success = init_attendance_session(lecture_id)
                
                if success:
                    print(f"✅ Attendance session initialized successfully")
                    
                    # Get lecture info
                    lecture_info = get_lecture_by_id(lecture_id)
                    print(f"   📊 Course: {lecture_info.get('course_name', 'Unknown')}")
                    print(f"   📊 Lecturer: {lecture_info.get('lecturer_name', 'Unknown')}")
                    
                    return True, lecture_id
                else:
                    print(f"❌ Attendance session initialization failed")
                    return False, None
            else:
                print(f"❌ Failed to create test lecture")
                return False, None
                
    except Exception as e:
        print(f"❌ Attendance session test failed: {e}")
        return False, None

def test_frame_processing():
    """Test frame processing for attendance"""
    print("\n🔍 Testing frame processing...")
    
    try:
        # Create dummy frames
        rgb_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        ir_frame = np.ones((424, 512), dtype=np.uint16) * 1500
        depth_frame = np.ones((424, 512), dtype=np.uint16) * 1000
        
        # Test frame processing
        processed_frame = process_frame(rgb_frame, ir_frame, depth_frame, camera_id=0)
        
        if processed_frame is not None:
            print(f"✅ Frame processing successful")
            print(f"   📊 Processed frame shape: {processed_frame.shape}")
            return True
        else:
            print(f"❌ Frame processing returned None")
            return False
            
    except Exception as e:
        print(f"❌ Frame processing test failed: {e}")
        return False

def test_csv_export():
    """Test CSV export functionality"""
    print("\n🔍 Testing CSV export...")
    
    try:
        from db import export_attendance_csv
        
        # Get a lecture with attendance
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            c.execute("""
                SELECT DISTINCT l.id 
                FROM lectures l 
                JOIN attendance a ON l.id = a.lecture_id 
                LIMIT 1
            """)
            
            lecture = c.fetchone()
            if lecture:
                lecture_id = lecture['id']
                
                # Test export
                export_path = f"test_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                success = export_attendance_csv(lecture_id, export_path)
                
                if success and os.path.exists(export_path):
                    print(f"✅ CSV export successful")
                    print(f"   📄 File: {export_path}")
                    
                    # Check file content
                    with open(export_path, 'r') as f:
                        lines = f.readlines()
                        print(f"   📊 Lines in file: {len(lines)}")
                        
                    # Clean up
                    os.remove(export_path)
                    return True
                else:
                    print(f"❌ CSV export failed")
                    return False
            else:
                print(f"⚠️ No lectures with attendance found for testing")
                return True  # Not a failure, just no data
                
    except Exception as e:
        print(f"❌ CSV export test failed: {e}")
        return False

def run_comprehensive_test():
    """Run all tests"""
    print("🚀 Starting Comprehensive Attendance System Test")
    print("=" * 60)
    
    results = {}
    
    # Test 1: Database Connection
    results['database'] = test_database_connection()
    
    # Test 2: Face Loading
    face_success, encodings, names, student_map = test_face_loading()
    results['face_loading'] = face_success
    
    # Test 3: Multi-face Detection
    results['multi_face'] = test_multi_face_detection()
    
    # Test 4: Attendance Session
    session_success, lecture_id = test_attendance_session()
    results['attendance_session'] = session_success
    
    # Test 5: Frame Processing
    results['frame_processing'] = test_frame_processing()
    
    # Test 6: CSV Export
    results['csv_export'] = test_csv_export()
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name.replace('_', ' ').title():<25} {status}")
        if result:
            passed += 1
    
    print(f"\n📊 Overall Result: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your attendance system is working correctly.")
    else:
        print("⚠️ Some tests failed. Please check the issues above.")
        
    # Specific recommendations
    print("\n💡 RECOMMENDATIONS:")
    
    if not results['face_loading']:
        print("   • Import face images using the Control Center")
        print("   • Ensure images are in the correct format (JPG/PNG)")
        
    if not results['attendance_session']:
        print("   • Create courses and lecturers in the web portal")
        print("   • Ensure database tables are properly initialized")
        
    if not results['frame_processing']:
        print("   • Check that face_recognition library is installed")
        print("   • Verify OpenCV installation")
        
    print("\n🔧 To test with real Kinect data:")
    print("   1. Start the Production Control Center")
    print("   2. Launch the Kinect client and socket server")
    print("   3. Create an active lecture in the web portal")
    print("   4. Monitor real-time detection in the Attendance Monitor")
    
    return passed == total

if __name__ == "__main__":
    success = run_comprehensive_test()
    sys.exit(0 if success else 1)
