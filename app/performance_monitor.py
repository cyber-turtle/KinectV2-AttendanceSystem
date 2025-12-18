#!/usr/bin/env python3
"""
Performance Monitor for Multi-Camera Classroom System
Monitors face detection capacity, FPS, and system performance
"""

import time
import threading
from datetime import datetime, timedelta
from collections import deque, defaultdict
import psutil
import json

class PerformanceMonitor:
    """Monitor system performance for multi-camera face detection"""
    
    def __init__(self):
        self.metrics = {
            'face_detection': defaultdict(deque),  # Per camera face counts
            'processing_times': defaultdict(deque),  # Per camera processing times
            'fps_actual': defaultdict(deque),  # Actual FPS per camera
            'system_resources': deque(maxlen=100),  # System CPU/Memory
            'recognition_accuracy': deque(maxlen=1000),  # Recognition success rate
            'total_faces_per_frame': deque(maxlen=100),  # Total faces across all cameras
        }
        
        self.camera_stats = {}  # Per-camera statistics
        self.system_stats = {}  # Overall system statistics
        self.max_window_size = 100  # Keep last 100 measurements
        
        # Performance thresholds
        self.thresholds = {
            'max_faces_per_camera': 25,
            'min_fps': 15,
            'max_cpu_usage': 80,
            'max_memory_usage': 85,
            'min_recognition_accuracy': 0.8
        }
        
        self.monitoring = False
        self.monitor_thread = None
        
    def start_monitoring(self):
        """Start performance monitoring"""
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        print("📊 Performance monitoring started")
        
    def stop_monitoring(self):
        """Stop performance monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
        print("📊 Performance monitoring stopped")
        
    def record_face_detection(self, camera_id, face_count, processing_time):
        """Record face detection metrics"""
        current_time = time.time()
        
        # Record face count
        self.metrics['face_detection'][camera_id].append((current_time, face_count))
        
        # Record processing time
        self.metrics['processing_times'][camera_id].append((current_time, processing_time))
        
        # Calculate FPS
        face_times = self.metrics['face_detection'][camera_id]
        if len(face_times) >= 2:
            time_diff = face_times[-1][0] - face_times[-2][0]
            if time_diff > 0:
                fps = 1.0 / time_diff
                self.metrics['fps_actual'][camera_id].append((current_time, fps))
        
        # Limit deque sizes
        for metric in ['face_detection', 'processing_times', 'fps_actual']:
            if len(self.metrics[metric][camera_id]) > self.max_window_size:
                self.metrics[metric][camera_id].popleft()
                
        # Calculate total faces across all cameras
        total_faces = sum(data[-1][1] for data in self.metrics['face_detection'].values() if data)
        self.metrics['total_faces_per_frame'].append((current_time, total_faces))
        
    def record_recognition_result(self, success):
        """Record face recognition success/failure"""
        current_time = time.time()
        self.metrics['recognition_accuracy'].append((current_time, 1 if success else 0))
        
    def _monitor_loop(self):
        """Background monitoring loop"""
        while self.monitoring:
            try:
                # Record system resources
                cpu_percent = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                
                current_time = time.time()
                self.metrics['system_resources'].append((
                    current_time, 
                    cpu_percent, 
                    memory.percent
                ))
                
                # Update statistics
                self._update_statistics()
                
                time.sleep(1)  # Monitor every second
                
            except Exception as e:
                print(f"Error in performance monitoring: {e}")
                
    def _update_statistics(self):
        """Update performance statistics"""
        current_time = time.time()
        window_start = current_time - 30  # Last 30 seconds
        
        # Per-camera statistics
        for camera_id in self.metrics['face_detection'].keys():
            # Face detection stats
            recent_faces = [
                count for timestamp, count in self.metrics['face_detection'][camera_id]
                if timestamp > window_start
            ]
            
            # FPS stats
            recent_fps = [
                fps for timestamp, fps in self.metrics['fps_actual'][camera_id]
                if timestamp > window_start
            ]
            
            # Processing time stats
            recent_times = [
                proc_time for timestamp, proc_time in self.metrics['processing_times'][camera_id]
                if timestamp > window_start
            ]
            
            self.camera_stats[camera_id] = {
                'avg_faces': sum(recent_faces) / len(recent_faces) if recent_faces else 0,
                'max_faces': max(recent_faces) if recent_faces else 0,
                'avg_fps': sum(recent_fps) / len(recent_fps) if recent_fps else 0,
                'avg_processing_time': sum(recent_times) / len(recent_times) if recent_times else 0,
                'face_count_samples': len(recent_faces)
            }
            
        # System-wide statistics
        recent_resources = [
            (cpu, mem) for timestamp, cpu, mem in self.metrics['system_resources']
            if timestamp > window_start
        ]
        
        recent_accuracy = [
            success for timestamp, success in self.metrics['recognition_accuracy']
            if timestamp > window_start
        ]
        
        recent_total_faces = [
            total for timestamp, total in self.metrics['total_faces_per_frame']
            if timestamp > window_start
        ]
        
        self.system_stats = {
            'avg_cpu': sum(cpu for cpu, mem in recent_resources) / len(recent_resources) if recent_resources else 0,
            'avg_memory': sum(mem for cpu, mem in recent_resources) / len(recent_resources) if recent_resources else 0,
            'recognition_accuracy': sum(recent_accuracy) / len(recent_accuracy) if recent_accuracy else 0,
            'avg_total_faces': sum(recent_total_faces) / len(recent_total_faces) if recent_total_faces else 0,
            'max_total_faces': max(recent_total_faces) if recent_total_faces else 0,
            'active_cameras': len(self.camera_stats)
        }
        
    def get_performance_report(self):
        """Generate comprehensive performance report"""
        self._update_statistics()
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'system_stats': self.system_stats,
            'camera_stats': self.camera_stats,
            'performance_alerts': self._check_performance_alerts(),
            'capacity_analysis': self._analyze_capacity(),
            'recommendations': self._generate_recommendations()
        }
        
        return report
        
    def _check_performance_alerts(self):
        """Check for performance issues"""
        alerts = []
        
        # Check system resources
        if self.system_stats.get('avg_cpu', 0) > self.thresholds['max_cpu_usage']:
            alerts.append({
                'type': 'HIGH_CPU',
                'message': f"High CPU usage: {self.system_stats['avg_cpu']:.1f}%",
                'severity': 'WARNING'
            })
            
        if self.system_stats.get('avg_memory', 0) > self.thresholds['max_memory_usage']:
            alerts.append({
                'type': 'HIGH_MEMORY',
                'message': f"High memory usage: {self.system_stats['avg_memory']:.1f}%",
                'severity': 'WARNING'
            })
            
        # Check recognition accuracy
        if self.system_stats.get('recognition_accuracy', 1) < self.thresholds['min_recognition_accuracy']:
            alerts.append({
                'type': 'LOW_ACCURACY',
                'message': f"Low recognition accuracy: {self.system_stats['recognition_accuracy']:.1%}",
                'severity': 'ERROR'
            })
            
        # Check per-camera performance
        for camera_id, stats in self.camera_stats.items():
            if stats['max_faces'] > self.thresholds['max_faces_per_camera']:
                alerts.append({
                    'type': 'TOO_MANY_FACES',
                    'message': f"Camera {camera_id}: {stats['max_faces']} faces (max recommended: {self.thresholds['max_faces_per_camera']})",
                    'severity': 'WARNING'
                })
                
            if stats['avg_fps'] < self.thresholds['min_fps']:
                alerts.append({
                    'type': 'LOW_FPS',
                    'message': f"Camera {camera_id}: Low FPS {stats['avg_fps']:.1f}",
                    'severity': 'WARNING'
                })
                
        return alerts
        
    def _analyze_capacity(self):
        """Analyze system capacity"""
        max_total_faces = self.system_stats.get('max_total_faces', 0)
        avg_total_faces = self.system_stats.get('avg_total_faces', 0)
        active_cameras = self.system_stats.get('active_cameras', 0)
        
        # Calculate theoretical capacity
        theoretical_max = active_cameras * self.thresholds['max_faces_per_camera']
        
        capacity_usage = (max_total_faces / theoretical_max) if theoretical_max > 0 else 0
        
        return {
            'current_max_faces': max_total_faces,
            'current_avg_faces': avg_total_faces,
            'theoretical_max_faces': theoretical_max,
            'capacity_usage_percent': capacity_usage * 100,
            'active_cameras': active_cameras,
            'faces_per_camera_avg': avg_total_faces / active_cameras if active_cameras > 0 else 0
        }
        
    def _generate_recommendations(self):
        """Generate performance recommendations"""
        recommendations = []
        
        capacity = self._analyze_capacity()
        
        if capacity['capacity_usage_percent'] > 80:
            recommendations.append("Consider adding more cameras to distribute the load")
            recommendations.append("Optimize face detection parameters for better performance")
            
        if self.system_stats.get('avg_cpu', 0) > 70:
            recommendations.append("Consider reducing FPS or face detection frequency")
            recommendations.append("Enable GPU acceleration if available")
            
        if self.system_stats.get('recognition_accuracy', 1) < 0.85:
            recommendations.append("Improve lighting conditions in the classroom")
            recommendations.append("Consider increasing JPEG quality")
            recommendations.append("Add more training images for students")
            
        for camera_id, stats in self.camera_stats.items():
            if stats['avg_processing_time'] > 0.1:  # 100ms
                recommendations.append(f"Camera {camera_id}: Optimize processing pipeline")
                
        return recommendations
        
    def print_live_stats(self):
        """Print live performance statistics"""
        report = self.get_performance_report()
        
        print("\n" + "="*60)
        print("📊 LIVE PERFORMANCE MONITOR")
        print("="*60)
        
        # System stats
        sys_stats = report['system_stats']
        print(f"🖥️  System: CPU {sys_stats.get('avg_cpu', 0):.1f}% | Memory {sys_stats.get('avg_memory', 0):.1f}%")
        print(f"👥 Total Faces: {sys_stats.get('avg_total_faces', 0):.1f} avg | {sys_stats.get('max_total_faces', 0)} max")
        print(f"🎯 Recognition: {sys_stats.get('recognition_accuracy', 0):.1%} accuracy")
        print(f"📷 Active Cameras: {sys_stats.get('active_cameras', 0)}")
        
        # Per-camera stats
        for camera_id, stats in report['camera_stats'].items():
            print(f"📷 Camera {camera_id}: {stats['avg_faces']:.1f} faces | {stats['avg_fps']:.1f} FPS | {stats['avg_processing_time']*1000:.1f}ms")
            
        # Alerts
        alerts = report['performance_alerts']
        if alerts:
            print("\n⚠️  ALERTS:")
            for alert in alerts:
                print(f"   {alert['severity']}: {alert['message']}")
                
        # Capacity analysis
        capacity = report['capacity_analysis']
        print(f"\n📊 Capacity: {capacity['capacity_usage_percent']:.1f}% used ({capacity['current_max_faces']}/{capacity['theoretical_max_faces']} faces)")
        
        print("="*60)


# Global performance monitor instance
performance_monitor = PerformanceMonitor()

def start_performance_monitoring():
    """Start global performance monitoring"""
    performance_monitor.start_monitoring()
    
def stop_performance_monitoring():
    """Stop global performance monitoring"""
    performance_monitor.stop_monitoring()
    
def record_face_detection_performance(camera_id, face_count, processing_time):
    """Record face detection performance"""
    performance_monitor.record_face_detection(camera_id, face_count, processing_time)
    
def record_recognition_performance(success):
    """Record recognition performance"""
    performance_monitor.record_recognition_result(success)
    
def get_performance_report():
    """Get current performance report"""
    return performance_monitor.get_performance_report()
    
def print_live_performance():
    """Print live performance statistics"""
    performance_monitor.print_live_stats()


if __name__ == "__main__":
    # Test the performance monitor
    monitor = PerformanceMonitor()
    monitor.start_monitoring()
    
    try:
        # Simulate some data
        import random
        for i in range(10):
            camera_id = random.randint(1, 3)
            face_count = random.randint(5, 20)
            processing_time = random.uniform(0.02, 0.08)
            
            monitor.record_face_detection(camera_id, face_count, processing_time)
            monitor.record_recognition_result(random.choice([True, True, True, False]))  # 75% success
            
            time.sleep(1)
            
        # Print report
        monitor.print_live_stats()
        
    finally:
        monitor.stop_monitoring()
