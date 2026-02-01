#!/usr/bin/env python3
"""
COPWATCH - Automated Police Violence Detection & Evidence Preservation
Monitors livestreams, detects violence, backs up evidence before deletion
Part of the Coalition's Accountability Infrastructure
"""

import cv2
import numpy as np
import torch
import json
import hashlib
import time
import os
import threading
import queue
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import logging

# For stream capture
import streamlink
import youtube_dl
import requests

# For evidence preservation
import boto3  # For cloud backup
from cryptography.fernet import Fernet
import sqlite3

# For notifications
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("COPWATCH")

class ViolenceDetector:
    """
    AI-powered detection of police violence in video streams
    Uses pose estimation and action recognition
    """

    def __init__(self):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")

        # Violence indicators
        self.violence_patterns = {
            'baton_strike': {'confidence': 0.0, 'evidence': []},
            'kick': {'confidence': 0.0, 'evidence': []},
            'punch': {'confidence': 0.0, 'evidence': []},
            'chokehold': {'confidence': 0.0, 'evidence': []},
            'takedown': {'confidence': 0.0, 'evidence': []},
            'weapon_drawn': {'confidence': 0.0, 'evidence': []},
            'chemical_weapon': {'confidence': 0.0, 'evidence': []},
            'taser_deployment': {'confidence': 0.0, 'evidence': []},
        }

        # Load models
        self.load_models()

        # Evidence queue
        self.evidence_queue = queue.Queue()
        self.backup_thread = None

    def load_models(self):
        """Load AI models for detection"""
        try:
            # YOLO for object detection (people, weapons)
            self.yolo = self.load_yolo()

            # Pose estimation for body positions
            self.pose_model = self.load_pose_model()

            # Action recognition for violence detection
            self.action_model = self.load_action_model()

            logger.info("Models loaded successfully")
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            # Fall back to basic detection
            self.basic_mode = True

    def load_yolo(self):
        """Load YOLO for person and weapon detection"""
        # In production, use YOLOv8
        # For now, using OpenCV's built-in cascade classifiers
        return cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    def load_pose_model(self):
        """Load pose estimation model"""
        # In production, use MediaPipe or OpenPose
        # Placeholder for now
        return None

    def load_action_model(self):
        """Load action recognition model"""
        # In production, use trained violence detection model
        # Placeholder for now
        return None

    def analyze_frame(self, frame: np.ndarray) -> Dict:
        """
        Analyze single frame for violence indicators
        """
        results = {
            'timestamp': datetime.now().isoformat(),
            'detections': [],
            'confidence': 0.0,
            'alert_level': 'normal'
        }

        # Detect people
        people = self.detect_people(frame)
        results['people_count'] = len(people)

        # Detect weapons
        weapons = self.detect_weapons(frame)
        if weapons:
            results['detections'].append({
                'type': 'weapon_visible',
                'confidence': 0.8,
                'details': weapons
            })
            results['alert_level'] = 'high'

        # Detect aggressive poses
        if self.pose_model:
            poses = self.analyze_poses(frame, people)
            aggressive = self.detect_aggressive_poses(poses)
            if aggressive:
                results['detections'].append({
                    'type': 'aggressive_pose',
                    'confidence': aggressive['confidence'],
                    'details': aggressive
                })

        # Detect rapid motion (indicates struggle)
        motion = self.detect_rapid_motion(frame)
        if motion > 0.7:
            results['detections'].append({
                'type': 'rapid_motion',
                'confidence': motion,
                'details': 'Potential struggle detected'
            })
            results['alert_level'] = 'medium' if results['alert_level'] == 'normal' else results['alert_level']

        # Chemical weapons detection (tear gas creates haze)
        if self.detect_chemical_weapons(frame):
            results['detections'].append({
                'type': 'chemical_weapon',
                'confidence': 0.9,
                'details': 'Tear gas or smoke detected'
            })
            results['alert_level'] = 'critical'

        # Calculate overall confidence
        if results['detections']:
            results['confidence'] = max([d['confidence'] for d in results['detections']])

        return results

    def detect_people(self, frame):
        """Detect people in frame"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if hasattr(self, 'yolo'):
            faces = self.yolo.detectMultiScale(gray, 1.1, 4)
            return faces
        return []

    def detect_weapons(self, frame):
        """Detect weapons (batons, guns, etc)"""
        # Use color and shape detection for basic weapon identification
        weapons = []

        # Detect baton-like objects (long, thin, dark)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 100, minLineLength=100, maxLineGap=10)

        if lines is not None and len(lines) > 5:
            weapons.append('possible_baton')

        # Detect gun-like shapes
        # In production, use trained model

        return weapons

    def analyze_poses(self, frame, people):
        """Analyze body poses of detected people"""
        poses = []
        # In production, use MediaPipe or OpenPose
        # For now, return empty
        return poses

    def detect_aggressive_poses(self, poses):
        """Detect aggressive or violent poses"""
        # Look for raised arms, striking positions, etc
        return None

    def detect_rapid_motion(self, frame):
        """Detect rapid motion indicating violence"""
        if not hasattr(self, 'prev_frame'):
            self.prev_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            return 0.0

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Calculate frame difference
        diff = cv2.absdiff(self.prev_frame, gray)
        self.prev_frame = gray

        # Calculate motion score
        motion_score = np.mean(diff) / 255.0

        return min(motion_score * 3, 1.0)  # Scale and cap at 1.0

    def detect_chemical_weapons(self, frame):
        """Detect tear gas or smoke (causes haze)"""
        # Check for hazy/foggy appearance
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Low contrast indicates haze
        contrast = gray.std()

        # White/gray smoke detection
        white_pixels = np.sum(gray > 200) / gray.size

        if contrast < 30 and white_pixels > 0.3:
            return True

        return False


class StreamMonitor:
    """
    Monitors livestreams from various platforms
    """

    def __init__(self, detector: ViolenceDetector):
        self.detector = detector
        self.active_streams = {}
        self.evidence_recorder = EvidenceRecorder()

    def monitor_stream(self, url: str, source_name: str = "unknown"):
        """
        Monitor a livestream for police violence
        """
        logger.info(f"Monitoring stream: {url}")

        try:
            # Get stream URL based on platform
            stream_url = self.get_stream_url(url)

            # Open video stream
            cap = cv2.VideoCapture(stream_url)

            frame_count = 0
            incident_detected = False
            incident_frames = []

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                frame_count += 1

                # Analyze every 5th frame for performance
                if frame_count % 5 == 0:
                    results = self.detector.analyze_frame(frame)

                    # Check for violence
                    if results['alert_level'] != 'normal':
                        if not incident_detected:
                            incident_detected = True
                            logger.warning(f"INCIDENT DETECTED: {results}")
                            incident_frames = []

                        # Record evidence
                        incident_frames.append({
                            'frame': frame.copy(),
                            'analysis': results,
                            'frame_number': frame_count
                        })

                        # Trigger immediate backup if critical
                        if results['alert_level'] == 'critical':
                            self.evidence_recorder.emergency_backup(
                                incident_frames,
                                source_name,
                                url
                            )

                    elif incident_detected and len(incident_frames) > 0:
                        # Incident ended, save evidence
                        self.evidence_recorder.save_incident(
                            incident_frames,
                            source_name,
                            url
                        )
                        incident_detected = False
                        incident_frames = []

                # Display frame (for debugging)
                if frame_count % 30 == 0:  # Every second at 30fps
                    self.display_status(frame, results if 'results' in locals() else None)

            cap.release()

        except Exception as e:
            logger.error(f"Error monitoring stream: {e}")

    def get_stream_url(self, url: str) -> str:
        """Get actual stream URL from platform URL"""
        try:
            # Try streamlink first
            streams = streamlink.streams(url)
            if streams:
                best = streams['best']
                return best.url
        except:
            pass

        # Fallback to youtube-dl
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'format': 'best'
            }
            with youtube_dl.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return info['url']
        except:
            pass

        # Return original URL as last resort
        return url

    def display_status(self, frame, results):
        """Display monitoring status"""
        if results:
            status = f"Alert: {results.get('alert_level', 'normal')}"
            confidence = f"Confidence: {results.get('confidence', 0):.2f}"

            cv2.putText(frame, status, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, confidence, (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    def monitor_multiple(self, stream_urls: List[str]):
        """Monitor multiple streams simultaneously"""
        threads = []
        for url in stream_urls:
            thread = threading.Thread(
                target=self.monitor_stream,
                args=(url, self.get_source_name(url))
            )
            thread.start()
            threads.append(thread)

        # Wait for all threads
        for thread in threads:
            thread.join()

    def get_source_name(self, url: str) -> str:
        """Extract source name from URL"""
        if 'twitter.com' in url or 'x.com' in url:
            return 'twitter'
        elif 'facebook.com' in url or 'fb.com' in url:
            return 'facebook'
        elif 'youtube.com' in url or 'youtu.be' in url:
            return 'youtube'
        elif 'twitch.tv' in url:
            return 'twitch'
        elif 'instagram.com' in url:
            return 'instagram'
        elif 'tiktok.com' in url:
            return 'tiktok'
        else:
            return 'unknown'


class EvidenceRecorder:
    """
    Records and backs up evidence of police violence
    Ensures preservation even if original deleted
    """

    def __init__(self):
        self.db = self.init_database()
        self.encryption_key = self.load_or_generate_key()
        self.backup_locations = []
        self.setup_backup_locations()

    def init_database(self):
        """Initialize evidence database"""
        conn = sqlite3.connect('copwatch_evidence.db')
        c = conn.cursor()

        c.execute('''CREATE TABLE IF NOT EXISTS incidents
                    (id TEXT PRIMARY KEY,
                     timestamp INTEGER,
                     source TEXT,
                     url TEXT,
                     alert_level TEXT,
                     confidence REAL,
                     description TEXT,
                     video_hash TEXT,
                     backup_locations TEXT,
                     verified BOOLEAN DEFAULT 0)''')

        c.execute('''CREATE TABLE IF NOT EXISTS frames
                    (id INTEGER PRIMARY KEY AUTOINCREMENT,
                     incident_id TEXT,
                     frame_number INTEGER,
                     analysis TEXT,
                     image_path TEXT,
                     FOREIGN KEY(incident_id) REFERENCES incidents(id))''')

        conn.commit()
        return conn

    def load_or_generate_key(self):
        """Load or generate encryption key"""
        key_file = 'copwatch.key'
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
            return key

    def setup_backup_locations(self):
        """Setup multiple backup locations"""
        # Local backup
        self.backup_locations.append({
            'type': 'local',
            'path': 'evidence_backup/'
        })

        # Cloud backups (configure with your credentials)
        # AWS S3
        # self.backup_locations.append({
        #     'type': 's3',
        #     'bucket': 'copwatch-evidence',
        #     'region': 'us-west-2'
        # })

        # IPFS for decentralized backup
        # self.backup_locations.append({
        #     'type': 'ipfs',
        #     'gateway': 'http://localhost:5001'
        # })

    def save_incident(self, frames: List[Dict], source: str, url: str):
        """Save incident evidence"""
        incident_id = self.generate_incident_id(source)
        timestamp = int(time.time())

        logger.info(f"Saving incident: {incident_id}")

        # Create incident directory
        incident_dir = f"evidence/{incident_id}"
        os.makedirs(incident_dir, exist_ok=True)

        # Save video compilation
        video_path = self.compile_video(frames, incident_dir)
        video_hash = self.hash_file(video_path)

        # Save individual frames
        frame_paths = []
        for i, frame_data in enumerate(frames):
            frame_path = f"{incident_dir}/frame_{i:04d}.jpg"
            cv2.imwrite(frame_path, frame_data['frame'])
            frame_paths.append(frame_path)

            # Save frame analysis
            self.save_frame_analysis(incident_id, i, frame_data['analysis'], frame_path)

        # Calculate overall confidence
        confidence = max([f['analysis']['confidence'] for f in frames])
        alert_level = frames[0]['analysis']['alert_level']

        # Generate description
        description = self.generate_description(frames)

        # Backup to multiple locations
        backup_locs = self.backup_evidence(incident_dir)

        # Save to database
        c = self.db.cursor()
        c.execute('''INSERT INTO incidents VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                 (incident_id, timestamp, source, url, alert_level,
                  confidence, description, video_hash,
                  json.dumps(backup_locs), 0))
        self.db.commit()

        # Send alerts
        self.send_alerts(incident_id, description, confidence)

        logger.info(f"Incident saved: {incident_id}")
        return incident_id

    def emergency_backup(self, frames: List[Dict], source: str, url: str):
        """Emergency backup for critical incidents"""
        logger.critical("EMERGENCY BACKUP INITIATED")

        # Save immediately to all backup locations
        incident_id = f"EMERGENCY_{self.generate_incident_id(source)}"

        # Quick save to local
        emergency_dir = f"emergency/{incident_id}"
        os.makedirs(emergency_dir, exist_ok=True)

        # Save key frames only for speed
        key_frames = frames[::5]  # Every 5th frame
        for i, frame_data in enumerate(key_frames):
            cv2.imwrite(f"{emergency_dir}/emergency_{i}.jpg", frame_data['frame'])

        # Immediate cloud backup
        self.emergency_cloud_backup(emergency_dir)

        # Alert all channels
        self.emergency_alert(incident_id, source, url)

    def compile_video(self, frames: List[Dict], output_dir: str) -> str:
        """Compile frames into video evidence"""
        output_path = f"{output_dir}/incident.mp4"

        if not frames:
            return None

        # Get frame dimensions
        height, width = frames[0]['frame'].shape[:2]

        # Create video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, 30.0, (width, height))

        for frame_data in frames:
            # Add analysis overlay
            frame = self.add_analysis_overlay(
                frame_data['frame'].copy(),
                frame_data['analysis']
            )
            out.write(frame)

        out.release()
        return output_path

    def add_analysis_overlay(self, frame, analysis):
        """Add analysis data as overlay on frame"""
        # Add timestamp
        cv2.putText(frame, analysis['timestamp'], (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Add alert level
        color = (0, 255, 0)  # Green
        if analysis['alert_level'] == 'medium':
            color = (0, 255, 255)  # Yellow
        elif analysis['alert_level'] == 'high':
            color = (0, 165, 255)  # Orange
        elif analysis['alert_level'] == 'critical':
            color = (0, 0, 255)  # Red

        cv2.putText(frame, f"Alert: {analysis['alert_level'].upper()}",
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        # Add detections
        y_offset = 90
        for detection in analysis.get('detections', []):
            text = f"{detection['type']}: {detection['confidence']:.2f}"
            cv2.putText(frame, text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset += 25

        return frame

    def generate_incident_id(self, source: str) -> str:
        """Generate unique incident ID"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        random_hash = hashlib.sha256(os.urandom(32)).hexdigest()[:8]
        return f"{source}_{timestamp}_{random_hash}"

    def hash_file(self, filepath: str) -> str:
        """Generate SHA256 hash of file"""
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def save_frame_analysis(self, incident_id: str, frame_num: int,
                           analysis: Dict, image_path: str):
        """Save frame analysis to database"""
        c = self.db.cursor()
        c.execute('''INSERT INTO frames (incident_id, frame_number, analysis, image_path)
                    VALUES (?, ?, ?, ?)''',
                 (incident_id, frame_num, json.dumps(analysis), image_path))
        self.db.commit()

    def generate_description(self, frames: List[Dict]) -> str:
        """Generate incident description from analysis"""
        detections = set()
        for frame in frames:
            for detection in frame['analysis'].get('detections', []):
                detections.add(detection['type'])

        description = f"Detected: {', '.join(detections)}"
        description += f" across {len(frames)} frames"

        return description

    def backup_evidence(self, evidence_dir: str) -> List[str]:
        """Backup evidence to multiple locations"""
        backup_locs = []

        for backup in self.backup_locations:
            if backup['type'] == 'local':
                # Local backup
                import shutil
                backup_path = os.path.join(backup['path'], os.path.basename(evidence_dir))
                shutil.copytree(evidence_dir, backup_path, dirs_exist_ok=True)
                backup_locs.append(f"local:{backup_path}")

            elif backup['type'] == 's3':
                # AWS S3 backup
                # self.backup_to_s3(evidence_dir, backup)
                # backup_locs.append(f"s3:{backup['bucket']}")
                pass

            elif backup['type'] == 'ipfs':
                # IPFS backup
                # ipfs_hash = self.backup_to_ipfs(evidence_dir)
                # backup_locs.append(f"ipfs:{ipfs_hash}")
                pass

        return backup_locs

    def emergency_cloud_backup(self, emergency_dir: str):
        """Emergency cloud backup for critical evidence"""
        # In production, immediately upload to multiple clouds
        logger.critical(f"Emergency backup initiated for {emergency_dir}")

    def send_alerts(self, incident_id: str, description: str, confidence: float):
        """Send alerts about incident"""
        logger.info(f"Sending alerts for incident {incident_id}")

        # In production:
        # - Send to legal observers
        # - Post to social media
        # - Alert journalists
        # - Notify activists

    def emergency_alert(self, incident_id: str, source: str, url: str):
        """Send emergency alerts for critical incidents"""
        logger.critical(f"EMERGENCY ALERT: {incident_id} from {source}")

        # In production:
        # - Immediate Twitter/Mastodon post
        # - SMS to emergency contacts
        # - Push notifications
        # - Legal hotline notification


def main():
    """Main COPWATCH monitoring system"""

    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║   ██████╗ ██████╗ ██████╗ ██╗    ██╗ █████╗ ████████╗ ██████╗██╗  ██╗
    ║  ██╔════╝██╔═══██╗██╔══██╗██║    ██║██╔══██╗╚══██╔══╝██╔════╝██║  ██║
    ║  ██║     ██║   ██║██████╔╝██║ █╗ ██║███████║   ██║   ██║     ███████║
    ║  ██║     ██║   ██║██╔═══╝ ██║███╗██║██╔══██║   ██║   ██║     ██╔══██║
    ║  ╚██████╗╚██████╔╝██║     ╚███╔███╔╝██║  ██║   ██║   ╚██████╗██║  ██║
    ║   ╚═════╝ ╚═════╝ ╚═╝      ╚══╝╚══╝ ╚═╝  ╚═╝   ╚═╝    ╚═════╝╚═╝  ╚═╝
    ║                                                              ║
    ║         Automated Police Violence Detection v1.0            ║
    ║         Preserving Evidence They Want Destroyed            ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝

    Watching the watchers. Recording the violence. Protecting the truth.
    """)

    # Initialize components
    detector = ViolenceDetector()
    monitor = StreamMonitor(detector)

    # Load stream URLs to monitor
    streams = [
        # Add livestream URLs here
        # "https://www.youtube.com/watch?v=...",
        # "https://www.facebook.com/live/...",
    ]

    if not streams:
        print("\nNo streams configured. Add URLs to monitor.")
        print("Example: python copwatch_detector.py --stream https://youtube.com/live/...")
        return

    print(f"\nMonitoring {len(streams)} streams...")
    print("Press Ctrl+C to stop\n")

    try:
        monitor.monitor_multiple(streams)
    except KeyboardInterrupt:
        print("\nShutting down COPWATCH...")

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='COPWATCH - Police Violence Detection')
    parser.add_argument('--stream', help='Livestream URL to monitor')
    parser.add_argument('--file', help='Video file to analyze')
    parser.add_argument('--camera', type=int, help='Camera device index')

    args = parser.parse_args()

    if args.stream or args.file or args.camera is not None:
        detector = ViolenceDetector()
        monitor = StreamMonitor(detector)

        if args.stream:
            monitor.monitor_stream(args.stream)
        elif args.file:
            monitor.monitor_stream(args.file, "file")
        elif args.camera is not None:
            monitor.monitor_stream(args.camera, "camera")
    else:
        main()