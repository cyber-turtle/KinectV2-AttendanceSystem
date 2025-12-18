#!/usr/bin/env python3
"""
Real-Time Attendance Monitor
Shows live face detection and attendance marking in real-time
"""

import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from datetime import datetime
import sqlite3
from db import DB_PATH, get_lecture_by_id, get_all_students

class AttendanceMonitorWidget(QWidget):
    """Widget to display real-time attendance monitoring"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.detected_faces = {}  # Track detected faces
        self.attendance_log = []  # Store attendance events
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Real-Time Attendance Monitor")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2196F3; margin: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Status section
        status_layout = QHBoxLayout()
        
        # Current lecture info
        lecture_group = QGroupBox("Current Lecture")
        lecture_layout = QVBoxLayout()
        
        self.lecture_label = QLabel("No active lecture")
        self.lecture_label.setStyleSheet("font-weight: bold;")
        lecture_layout.addWidget(self.lecture_label)
        
        self.course_label = QLabel("Course: N/A")
        lecture_layout.addWidget(self.course_label)
        
        self.time_label = QLabel("Time: N/A")
        lecture_layout.addWidget(self.time_label)
        
        lecture_group.setLayout(lecture_layout)
        status_layout.addWidget(lecture_group)
        
        # Detection stats
        stats_group = QGroupBox("Detection Statistics")
        stats_layout = QVBoxLayout()
        
        self.faces_detected_label = QLabel("Faces Detected: 0")
        self.faces_detected_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
        stats_layout.addWidget(self.faces_detected_label)
        
        self.students_recognized_label = QLabel("Students Recognized: 0")
        self.students_recognized_label.setStyleSheet("color: #2196F3; font-weight: bold;")
        stats_layout.addWidget(self.students_recognized_label)
        
        self.attendance_marked_label = QLabel("Attendance Marked: 0")
        self.attendance_marked_label.setStyleSheet("color: #FF9800; font-weight: bold;")
        stats_layout.addWidget(self.attendance_marked_label)
        
        stats_group.setLayout(stats_layout)
        status_layout.addWidget(stats_group)
        
        layout.addLayout(status_layout)
        
        # Live detection display
        detection_group = QGroupBox("Live Face Detection")
        detection_layout = QVBoxLayout()
        
        # Face detection list
        self.face_list = QListWidget()
        self.face_list.setMaximumHeight(150)
        detection_layout.addWidget(self.face_list)
        
        # Detection controls
        controls_layout = QHBoxLayout()
        
        self.detection_status = QLabel("● Detection: ACTIVE")
        self.detection_status.setStyleSheet("color: #4CAF50; font-weight: bold;")
        controls_layout.addWidget(self.detection_status)
        
        controls_layout.addStretch()
        
        self.clear_log_btn = QPushButton("Clear Log")
        self.clear_log_btn.clicked.connect(self.clear_detection_log)
        controls_layout.addWidget(self.clear_log_btn)
        
        detection_layout.addLayout(controls_layout)
        detection_group.setLayout(detection_layout)
        layout.addWidget(detection_group)
        
        # Attendance log
        log_group = QGroupBox("Attendance Log")
        log_layout = QVBoxLayout()
        
        self.attendance_table = QTableWidget()
        self.attendance_table.setColumnCount(4)
        self.attendance_table.setHorizontalHeaderLabels(["Time", "Student", "Status", "Confidence"])
        self.attendance_table.horizontalHeader().setStretchLastSection(True)
        self.attendance_table.setMaximumHeight(200)
        log_layout.addWidget(self.attendance_table)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)
        
        self.setLayout(layout)
        
        # Start monitoring timer
        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self.update_monitoring)
        self.monitor_timer.start(1000)  # Update every second
        
    def update_monitoring(self):
        """Update the monitoring display"""
        try:
            # Update current lecture info
            self.update_lecture_info()
            
            # Update detection statistics
            self.update_detection_stats()
            
            # Update face detection list
            self.update_face_detection_list()
            
            # Update attendance log
            self.update_attendance_log()
            
        except Exception as e:
            print(f"Error updating monitor: {e}")
            
    def update_lecture_info(self):
        """Update current lecture information"""
        try:
            # Check for active lectures
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                c = conn.cursor()
                c.execute("""
                    SELECT l.id, l.start_time, l.duration, c.code, c.title, lec.name as lecturer
                    FROM lectures l
                    JOIN courses c ON l.course_id = c.id
                    JOIN lecturers lec ON l.lecturer_id = lec.id
                    WHERE l.is_active = 1
                    ORDER BY l.start_time DESC
                    LIMIT 1
                """)
                
                lecture = c.fetchone()
                if lecture:
                    self.lecture_label.setText(f"Lecture ID: {lecture['id']}")
                    self.course_label.setText(f"Course: {lecture['code']} - {lecture['title']}")
                    
                    start_time = datetime.strptime(lecture['start_time'], '%Y-%m-%d %H:%M:%S')
                    elapsed = datetime.now() - start_time
                    elapsed_minutes = int(elapsed.total_seconds() / 60)
                    
                    self.time_label.setText(f"Started: {start_time.strftime('%H:%M')} (Elapsed: {elapsed_minutes}min)")
                else:
                    self.lecture_label.setText("No active lecture")
                    self.course_label.setText("Course: N/A")
                    self.time_label.setText("Time: N/A")
                    
        except Exception as e:
            print(f"Error updating lecture info: {e}")
            
    def update_detection_stats(self):
        """Update detection statistics"""
        try:
            # Count recent detections (last 30 seconds)
            current_time = datetime.now()
            recent_faces = sum(1 for timestamp in self.detected_faces.values() 
                             if (current_time - timestamp).total_seconds() < 30)
            
            self.faces_detected_label.setText(f"Faces Detected: {recent_faces}")
            
            # Count recognized students
            recognized_count = len([name for name in self.detected_faces.keys() if name != "Unknown"])
            self.students_recognized_label.setText(f"Students Recognized: {recognized_count}")
            
            # Count attendance records today
            with sqlite3.connect(DB_PATH) as conn:
                c = conn.cursor()
                today = datetime.now().strftime('%Y-%m-%d')
                c.execute("""
                    SELECT COUNT(*) FROM attendance a
                    JOIN lectures l ON a.lecture_id = l.id
                    WHERE DATE(l.start_time) = ?
                """, (today,))
                
                attendance_count = c.fetchone()[0]
                self.attendance_marked_label.setText(f"Attendance Marked: {attendance_count}")
                
        except Exception as e:
            print(f"Error updating stats: {e}")
            
    def update_face_detection_list(self):
        """Update the face detection list"""
        try:
            self.face_list.clear()
            current_time = datetime.now()
            
            # Show faces detected in the last 10 seconds
            for name, timestamp in self.detected_faces.items():
                if (current_time - timestamp).total_seconds() < 10:
                    time_str = timestamp.strftime('%H:%M:%S')
                    status = "✅ Recognized" if name != "Unknown" else "❓ Unknown"
                    
                    item_text = f"{time_str} - {name} ({status})"
                    item = QListWidgetItem(item_text)
                    
                    if name != "Unknown":
                        item.setBackground(QColor(200, 255, 200))  # Light green
                    else:
                        item.setBackground(QColor(255, 255, 200))  # Light yellow
                        
                    self.face_list.addItem(item)
                    
        except Exception as e:
            print(f"Error updating face list: {e}")
            
    def update_attendance_log(self):
        """Update the attendance log table"""
        try:
            # Get recent attendance records
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                c = conn.cursor()
                c.execute("""
                    SELECT a.timestamp, s.name, a.is_late, a.confidence
                    FROM attendance a
                    JOIN students s ON a.student_id = s.id
                    WHERE DATE(a.timestamp) = DATE('now')
                    ORDER BY a.timestamp DESC
                    LIMIT 20
                """)
                
                records = c.fetchall()
                
                self.attendance_table.setRowCount(len(records))
                
                for i, record in enumerate(records):
                    # Time
                    time_item = QTableWidgetItem(record['timestamp'].split(' ')[1][:8])  # HH:MM:SS
                    self.attendance_table.setItem(i, 0, time_item)
                    
                    # Student name
                    name_item = QTableWidgetItem(record['name'])
                    self.attendance_table.setItem(i, 1, name_item)
                    
                    # Status
                    status = "Late" if record['is_late'] else "On Time"
                    status_item = QTableWidgetItem(status)
                    if record['is_late']:
                        status_item.setBackground(QColor(255, 200, 200))  # Light red
                    else:
                        status_item.setBackground(QColor(200, 255, 200))  # Light green
                    self.attendance_table.setItem(i, 2, status_item)
                    
                    # Confidence
                    confidence = record['confidence'] if record['confidence'] else 0
                    confidence_item = QTableWidgetItem(f"{confidence:.2f}")
                    self.attendance_table.setItem(i, 3, confidence_item)
                    
        except Exception as e:
            print(f"Error updating attendance log: {e}")
            
    def add_face_detection(self, name, confidence=0.0):
        """Add a face detection event"""
        self.detected_faces[name] = datetime.now()
        
        # Add to attendance log if it's a recognized student
        if name != "Unknown":
            self.attendance_log.append({
                'time': datetime.now(),
                'name': name,
                'confidence': confidence,
                'status': 'Detected'
            })
            
    def clear_detection_log(self):
        """Clear the detection log"""
        self.detected_faces.clear()
        self.attendance_log.clear()
        self.face_list.clear()


class AttendanceMonitorWindow(QMainWindow):
    """Main window for attendance monitoring"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("Biometric Attendance System - Live Monitor")
        self.setGeometry(100, 100, 800, 700)
        
        # Central widget
        self.monitor_widget = AttendanceMonitorWidget()
        self.setCentralWidget(self.monitor_widget)
        
        # Menu bar
        menubar = self.menuBar()
        
        # View menu
        view_menu = menubar.addMenu('View')
        
        refresh_action = QAction('Refresh', self)
        refresh_action.setShortcut('F5')
        refresh_action.triggered.connect(self.monitor_widget.update_monitoring)
        view_menu.addAction(refresh_action)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Attendance monitoring active")


def main():
    """Main function to run the attendance monitor"""
    app = QApplication(sys.argv)
    app.setApplicationName("Attendance Monitor")
    
    window = AttendanceMonitorWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
