import sys
import os
import platform
import subprocess
import traceback
from pathlib import Path
from typing import List, Optional
import random
import math

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, 
    QPushButton, QLabel, QStackedWidget, QSplitter
)
from PySide6.QtCore import Qt, QThread, QTimer, Signal, QPropertyAnimation, QEasingCurve, QRect, QPointF
from PySide6.QtGui import QFont, QPixmap, QPalette, QColor, QBrush, QPen, QPainter

from .recovery_wizard import DriveSelectionWidget, ScanModeWidget, ScanProgressWidget, ResultsWidget, RecoveryWizardThread
from .advanced_recovery import AdvancedRecoveryEngine, RecoveryMode


class RealStarryBackground(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.stars = []
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_stars)
        self.animation_timer.start(50)  # Update every 50ms for smooth twinkling
        
        # Create stars when widget is first shown
        QTimer.singleShot(100, self.create_initial_stars)
    
    def create_initial_stars(self):
        """Create initial stars covering the entire widget"""
        self.create_stars()
        self.update()
    
    def create_stars(self):
        """Create realistic twinkling stars across the entire area"""
        self.stars = []
        width = max(800, self.width())
        height = max(600, self.height())
        
        # Adaptive star count based on screen area
        area = width * height
        star_density = 0.0003  # stars per pixel
        star_count = max(200, min(800, int(area * star_density)))
        
        for _ in range(star_count):
            star = {
                'x': random.randint(0, width),
                'y': random.randint(0, height),
                'size': random.choice([1, 1, 2, 2, 3]),  # Mostly small stars
                'base_brightness': random.uniform(0.3, 0.9),
                'current_brightness': random.uniform(0.3, 0.9),
                'twinkle_speed': random.uniform(0.02, 0.08),
                'twinkle_phase': random.uniform(0, 6.28),  # Random phase
                'color_type': random.choice(['white', 'white', 'white', 'pink', 'blue']),
                'flash_timer': random.randint(100, 500),  # For bright flashes
                'flash_counter': 0
            }
            self.stars.append(star)
    
    def update_stars(self):
        """Update star brightness for realistic twinkling"""
        for star in self.stars:
            # Basic sine wave twinkling
            star['twinkle_phase'] += star['twinkle_speed']
            if star['twinkle_phase'] > 6.28:
                star['twinkle_phase'] = 0
            
            # Calculate twinkling brightness
            twinkle_factor = 0.3 + 0.4 * (1 + math.sin(star['twinkle_phase'])) / 2
            base_brightness = star['base_brightness'] * twinkle_factor
            
            # Add occasional bright flashes (like real stars)
            star['flash_counter'] += 1
            if star['flash_counter'] >= star['flash_timer']:
                if random.random() < 0.1:  # 10% chance of flash
                    base_brightness = min(1.0, base_brightness + 0.5)
                star['flash_counter'] = 0
                star['flash_timer'] = random.randint(200, 800)
            
            # Add subtle random variations
            if random.random() < 0.05:  # 5% chance of random twinkle
                base_brightness += random.uniform(-0.2, 0.3)
            
            star['current_brightness'] = max(0.1, min(1.0, base_brightness))
        
        self.update()  # Trigger repaint
    
    def paintEvent(self, event):
        """Paint all the twinkling stars"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        for star in self.stars:
            # Get color based on type
            if star['color_type'] == 'pink':
                color = QColor(255, 105, 180)
            elif star['color_type'] == 'blue':
                color = QColor(173, 216, 230)
            else:  # white
                color = QColor(255, 255, 255)
            
            # Apply current brightness - much brighter
            alpha = int(255 * min(1.0, star['current_brightness'] * 1.8))
            color.setAlpha(alpha)
            
            # Draw star
            painter.setBrush(QBrush(color))
            painter.setPen(Qt.NoPen)
            
            star_size = star['size']
            # Make brighter stars slightly larger
            if star['current_brightness'] > 0.8:
                star_size += 1
            
            painter.drawEllipse(
                int(star['x'] - star_size/2), 
                int(star['y'] - star_size/2),
                star_size, 
                star_size
            )
    
    def resizeEvent(self, event):
        """Recreate stars when widget is resized"""
        super().resizeEvent(event)
        if hasattr(self, 'stars'):
            QTimer.singleShot(50, self.create_stars)




class OopsieDaisyMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.engine = AdvancedRecoveryEngine()
        self.recovery_thread = None
        self.current_step = 0
        self.found_files = []
        self.setup_ui()
        self.setup_style()
        
    def setup_ui(self):
        self.setWindowTitle("Oopsie Daisy - File Recovery")
        
        # Get screen dimensions and make UI adaptive
        screen = QApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()
        screen_width = screen_geometry.width()
        screen_height = screen_geometry.height()
        
        # Calculate adaptive window size (70-80% of screen size)
        if screen_width >= 1920:  # Large displays
            window_width = int(screen_width * 0.7)
            window_height = int(screen_height * 0.75)
        elif screen_width >= 1366:  # Medium displays  
            window_width = int(screen_width * 0.75)
            window_height = int(screen_height * 0.8)
        else:  # Small displays
            window_width = int(screen_width * 0.85)
            window_height = int(screen_height * 0.85)
            
        # Set minimum size based on screen size
        min_width = min(800, int(screen_width * 0.6))
        min_height = min(600, int(screen_height * 0.6))
        
        self.setMinimumSize(min_width, min_height)
        self.resize(window_width, window_height)
        
        # Center the window
        self.move(
            (screen_width - window_width) // 2,
            (screen_height - window_height) // 2
        )
        
        # Set adaptive font scaling
        if screen_width >= 1920:
            self.font_scale = 1.0  # Normal fonts for large screens
        elif screen_width >= 1366:
            self.font_scale = 0.9  # Slightly smaller fonts
        else:
            self.font_scale = 0.8  # Smaller fonts for small screens
        
        # Main container
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Add realistic starry background layer covering entire window
        self.starry_background = RealStarryBackground(central_widget)
        self.starry_background.setGeometry(0, 0, window_width, window_height)
        self.starry_background.lower()  # Send to back
        
        # Use splitter for resizable sidebar + main content design
        main_splitter = QSplitter(Qt.Horizontal, central_widget)
        main_splitter.setStyleSheet("QSplitter::handle { background: rgba(255, 105, 180, 0.3); width: 3px; }")
        
        # Main layout just contains the splitter
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(main_splitter)
        
        # Left sidebar - responsive width
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        
        # Set minimum and maximum width based on screen size
        min_sidebar_width = max(200, int(screen_width * 0.15))
        max_sidebar_width = max(350, int(screen_width * 0.25))
        
        sidebar.setMinimumWidth(min_sidebar_width)
        sidebar.setMaximumWidth(max_sidebar_width)
        
        sidebar_layout = QVBoxLayout(sidebar)
        
        # Adaptive spacing based on screen size
        margin = max(16, int(screen_width * 0.015))
        spacing = max(16, int(screen_height * 0.02))
        
        sidebar_layout.setContentsMargins(margin, margin, margin, margin)
        sidebar_layout.setSpacing(spacing)
        
        # Logo/Brand area
        brand_container = QWidget()
        brand_layout = QVBoxLayout(brand_container)
        brand_layout.setContentsMargins(0, 0, 0, 0)
        brand_layout.setSpacing(8)
        
        logo_label = QLabel("🐱")
        logo_label.setObjectName("logo")
        logo_label.setAlignment(Qt.AlignCenter)
        
        title_label = QLabel("Oopsie Daisy")
        title_label.setObjectName("brand-title")
        title_label.setAlignment(Qt.AlignCenter)
        
        tagline_label = QLabel("File Recovery Made Simple")
        tagline_label.setObjectName("tagline")
        tagline_label.setAlignment(Qt.AlignCenter)
        
        brand_layout.addWidget(logo_label)
        brand_layout.addWidget(title_label)
        brand_layout.addWidget(tagline_label)
        
        sidebar_layout.addWidget(brand_container)
        sidebar_layout.addSpacing(32)
        
        # Navigation buttons for wizard steps
        nav_container = QWidget()
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setSpacing(12)
        
        self.back_btn = QPushButton("⬅️ Back")
        self.back_btn.setObjectName("secondary-button")
        self.back_btn.clicked.connect(self.go_back)
        self.back_btn.setEnabled(False)
        
        self.next_btn = QPushButton("Next ➡️")
        self.next_btn.setObjectName("primary-button")
        self.next_btn.clicked.connect(self.go_next)
        
        nav_layout.addWidget(self.back_btn)
        nav_layout.addWidget(self.next_btn)
        
        sidebar_layout.addWidget(nav_container)
        sidebar_layout.addSpacing(24)
        
        # Hardware monitoring section in sidebar
        hardware_group = QWidget()
        hardware_group.setObjectName("stats-card")
        hardware_layout = QVBoxLayout(hardware_group)
        hardware_layout.setContentsMargins(16, 16, 16, 16)
        hardware_layout.setSpacing(8)
        
        hardware_title = QLabel("System Monitor")
        hardware_title.setObjectName("stats-title")
        hardware_layout.addWidget(hardware_title)
        
        # Create hardware monitor
        from .hardware_monitor_qt import HardwareMonitor
        self.sidebar_hardware_monitor = HardwareMonitor(self)
        
        # CPU stats
        self.sidebar_cpu_usage = QLabel("CPU: 0%")
        self.sidebar_cpu_usage.setStyleSheet("color: rgba(255, 255, 255, 0.9); font-size: 12px; margin: 2px 0;")
        hardware_layout.addWidget(self.sidebar_cpu_usage)
        
        self.sidebar_cpu_temp = QLabel("CPU temp: N/A")
        self.sidebar_cpu_temp.setStyleSheet("color: rgba(255, 255, 255, 0.7); font-size: 11px; margin: 1px 0;")
        hardware_layout.addWidget(self.sidebar_cpu_temp)
        
        # GPU stats - will be populated dynamically
        self.sidebar_gpu_labels = []
        self.sidebar_gpu_container = QWidget()
        self.sidebar_gpu_layout = QVBoxLayout(self.sidebar_gpu_container)
        self.sidebar_gpu_layout.setContentsMargins(0, 0, 0, 0)
        self.sidebar_gpu_layout.setSpacing(2)
        hardware_layout.addWidget(self.sidebar_gpu_container)
        
        # Memory stats
        self.sidebar_memory_usage = QLabel("RAM: 0%")
        self.sidebar_memory_usage.setStyleSheet("color: rgba(255, 255, 255, 0.9); font-size: 12px; margin: 2px 0;")
        hardware_layout.addWidget(self.sidebar_memory_usage)
        
        sidebar_layout.addWidget(hardware_group)
        
        # Connect hardware monitor to update function
        self.sidebar_hardware_monitor.stats_updated.connect(self.update_sidebar_hardware)
        self.sidebar_hardware_monitor.start_monitoring()
        sidebar_layout.addStretch()
        
        # Main content area with integrated wizard
        content_widget = QWidget()
        content_widget.setObjectName("main-content")
        
        content_layout = QVBoxLayout(content_widget)
        
        # Adaptive content margins and spacing
        content_margin = max(20, int(window_width * 0.03))
        content_spacing = max(16, int(window_height * 0.025))
        
        content_layout.setContentsMargins(content_margin, content_margin, content_margin, content_margin)
        content_layout.setSpacing(content_spacing)
        
        # Step indicator header
        self.step_indicator = QLabel("Step 1 of 4: Select Drive")
        self.step_indicator.setStyleSheet("color: #FF69B4; font-size: 18px; font-weight: bold; margin: 10px;")
        self.step_indicator.setAlignment(Qt.AlignCenter)
        content_layout.addWidget(self.step_indicator)
        
        # Stacked widget for wizard steps (integrated into main content)
        self.stack = QStackedWidget()
        
        # Step 1: Drive Selection
        self.drive_widget = DriveSelectionWidget(self.engine)
        self.drive_widget.drive_tree.itemSelectionChanged.connect(self.update_navigation)
        self.stack.addWidget(self.drive_widget)
        
        # Step 2: Scan Mode
        self.mode_widget = ScanModeWidget()
        self.stack.addWidget(self.mode_widget)
        
        # Step 3: Scan Progress
        self.progress_widget = ScanProgressWidget()
        self.progress_widget.cancel_button.clicked.connect(self.cancel_scan)
        self.stack.addWidget(self.progress_widget)
        
        # Step 4: Results
        self.results_widget = ResultsWidget()
        self.stack.addWidget(self.results_widget)
        
        content_layout.addWidget(self.stack)
        
        # Initialize navigation
        self.update_navigation()
        
        # Add widgets to splitter with responsive ratios
        main_splitter.addWidget(sidebar)
        main_splitter.addWidget(content_widget)
        
        # Set initial sizes: sidebar 20%, content 80%
        initial_sidebar_width = int(window_width * 0.2)
        initial_content_width = int(window_width * 0.8)
        main_splitter.setSizes([initial_sidebar_width, initial_content_width])
        
        # Set resize behavior: sidebar can shrink/grow, content gets remaining space
        main_splitter.setStretchFactor(0, 0)  # Sidebar doesn't stretch much
        main_splitter.setStretchFactor(1, 1)  # Content takes most stretching
    
    def resizeEvent(self, event):
        """Handle window resize to update starry background"""
        super().resizeEvent(event)
        if hasattr(self, 'starry_background'):
            new_size = event.size()
            self.starry_background.setGeometry(0, 0, new_size.width(), new_size.height())
            # The RealStarryBackground will recreate stars for the new size
        
    def setup_style(self):
        # Modern UI with blue starry sky + pink accents
        modern_style = """
        /* Main window - Clean blue sky background (stars added via graphics) */
        QMainWindow {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #1E3A8A, stop:0.3 #3B82F6, stop:0.6 #60A5FA, stop:1 #1E3A8A);
        }
        
        /* Sidebar styling */
        QWidget[objectName="sidebar"] {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 rgba(30, 58, 138, 0.95), stop:1 rgba(59, 130, 246, 0.85));
            border-right: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        /* Main content area */
        QWidget[objectName="main-content"] {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 0px;
        }
        
        /* Typography */
        QLabel {
            color: white;
            font-family: 'SF Pro Display', 'Segoe UI', system-ui, sans-serif;
            font-weight: 400;
        }
        
        QLabel[objectName="logo"] {
            font-size: 48px;
            margin: 8px;
        }
        
        QLabel[objectName="brand-title"] {
            color: #FF69B4;
            font-size: 28px;
            font-weight: 700;
            margin: 0;
        }
        
        QLabel[objectName="tagline"] {
            color: rgba(255, 255, 255, 0.8);
            font-size: 14px;
            font-weight: 300;
            margin: 4px 0 0 0;
        }
        
        QLabel[objectName="content-title"] {
            color: white;
            font-size: 32px;
            font-weight: 700;
        }
        
        QLabel[objectName="status-text"] {
            color: rgba(255, 255, 255, 0.7);
            font-size: 16px;
            font-weight: 400;
        }
        
        QLabel[objectName="stats-title"] {
            color: #FF69B4;
            font-size: 14px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        QLabel[objectName="stats-value"] {
            color: white;
            font-size: 24px;
            font-weight: 700;
            margin-top: 4px;
        }
        
        QLabel[objectName="progress-text"] {
            color: rgba(255, 255, 255, 0.8);
            font-size: 14px;
            font-weight: 500;
        }
        
        /* Modern buttons */
        QPushButton[objectName="primary-button"] {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #FF1493, stop:1 #C2185B);
            border: none;
            border-radius: 8px;
            color: white;
            font-size: 16px;
            font-weight: 600;
            padding: 12px 24px;
        }
        
        QPushButton[objectName="primary-button"]:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #FF69B4, stop:1 #FF1493);
        }
        
        QPushButton[objectName="primary-button"]:pressed {
            background: #C2185B;
        }
        
        QPushButton[objectName="secondary-button"] {
            background: rgba(255, 255, 255, 0.1);
            border: 2px solid #FF69B4;
            border-radius: 8px;
            color: #FF69B4;
            font-size: 16px;
            font-weight: 600;
            padding: 12px 24px;
        }
        
        QPushButton[objectName="secondary-button"]:hover {
            background: rgba(255, 105, 180, 0.2);
            color: white;
        }
        
        QPushButton[objectName="secondary-button"]:pressed {
            background: rgba(255, 105, 180, 0.3);
        }
        
        QPushButton:disabled {
            background: rgba(255, 255, 255, 0.05);
            border: 2px solid rgba(255, 255, 255, 0.2);
            color: rgba(255, 255, 255, 0.4);
        }
        
        QPushButton[objectName=\"folder-scan-button\"] {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #4A90E2, stop:1 #357ABD);
            border: none;
            border-radius: 8px;
            color: white;
            font-size: 16px;
            font-weight: 600;
            padding: 12px 24px;
        }
        
        QPushButton[objectName=\"folder-scan-button\"]:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #5BA0F2, stop:1 #4A90E2);
        }
        
        QPushButton[objectName=\"folder-scan-button\"]:pressed {
            background: #357ABD;
        }
        
        QPushButton[objectName=\"advanced-button\"] {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #8E44AD, stop:1 #6C3483);
            border: none;
            border-radius: 8px;
            color: white;
            font-size: 16px;
            font-weight: 600;
            padding: 12px 24px;
        }
        
        QPushButton[objectName=\"advanced-button\"]:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #9B59B6, stop:1 #8E44AD);
        }
        
        QPushButton[objectName=\"advanced-button\"]:pressed {
            background: #6C3483;
        }
        
        /* Stats card */
        QWidget[objectName="stats-card"] {
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 12px;
        }
        
        /* Files list */
        QListWidget[objectName="files-list"] {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 16px;
            color: white;
            font-size: 15px;
            outline: none;
        }
        
        QListWidget::item {
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 105, 180, 0.3);
            border-radius: 8px;
            padding: 16px;
            margin: 4px 0;
            color: white;
        }
        
        QListWidget::item:hover {
            background: rgba(255, 105, 180, 0.2);
            border: 1px solid #FF69B4;
        }
        
        QListWidget::item:selected {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 rgba(255, 20, 147, 0.6), stop:1 rgba(255, 105, 180, 0.6));
            border: 1px solid #FF1493;
            color: white;
            font-weight: 600;
        }
        
        /* Progress bar */
        QProgressBar[objectName="progress-bar"] {
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 6px;
            text-align: center;
            color: white;
            font-weight: 500;
            min-height: 8px;
        }
        
        QProgressBar::chunk {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #FF1493, stop:1 #FF69B4);
            border-radius: 4px;
            margin: 1px;
        }
        
        /* Scrollbars */
        QScrollBar:vertical {
            background: rgba(255, 255, 255, 0.1);
            width: 8px;
            border-radius: 4px;
        }
        
        QScrollBar::handle:vertical {
            background: rgba(255, 105, 180, 0.6);
            border-radius: 4px;
            min-height: 20px;
        }
        
        QScrollBar::handle:vertical:hover {
            background: rgba(255, 105, 180, 0.8);
        }
        """
        
        self.setStyleSheet(modern_style)
        
    def update_navigation(self):
        """Update navigation button states."""
        step_names = [
            "Step 1 of 4: Select Drive",
            "Step 2 of 4: Choose Scan Mode",
            "Step 3 of 4: Scanning...",
            "Step 4 of 4: Recovery Results"
        ]
        
        self.step_indicator.setText(step_names[self.current_step])
        
        self.back_btn.setEnabled(self.current_step > 0 and self.current_step != 2)
        
        if self.current_step == 0:
            self.next_btn.setText("Next ➡️")
            self.next_btn.setEnabled(self.drive_widget.get_selected_drive() is not None)
        elif self.current_step == 1:
            self.next_btn.setText("Start Scan 🚀")
            self.next_btn.setEnabled(True)
        elif self.current_step == 2:
            self.next_btn.setText("Scanning...")
            self.next_btn.setEnabled(False)
        elif self.current_step == 3:
            self.next_btn.setText("New Scan 🔄")
            self.next_btn.setEnabled(True)
    
    def go_back(self):
        """Go to previous step."""
        if self.current_step > 0:
            self.current_step -= 1
            self.stack.setCurrentIndex(self.current_step)
            self.update_navigation()
    
    def go_next(self):
        """Go to next step."""
        if self.current_step == 0:
            # Drive selection -> Scan mode
            self.current_step = 1
            self.stack.setCurrentIndex(self.current_step)
        elif self.current_step == 1:
            # Scan mode -> Start scan
            self.start_scan()
            self.current_step = 2
            self.stack.setCurrentIndex(self.current_step)
        elif self.current_step == 3:
            # Results -> Start over
            self.current_step = 0
            self.stack.setCurrentIndex(self.current_step)
        
        self.update_navigation()
    
    def start_scan(self):
        """Start the recovery scan."""
        drive_info = self.drive_widget.get_selected_drive()
        scan_mode = self.mode_widget.get_selected_mode()
        
        if not drive_info:
            return
        
        print(f"Starting {scan_mode.value} scan of {drive_info['device']}")
        
        # Update progress widget
        self.progress_widget.start_scan()
        
        # Start recovery thread
        self.recovery_thread = RecoveryWizardThread(self.engine, drive_info, scan_mode)
        self.recovery_thread.progress_updated.connect(self.progress_widget.update_progress)
        self.recovery_thread.files_found.connect(self.on_files_found)
        self.recovery_thread.scan_completed.connect(self.on_scan_completed)
        self.recovery_thread.error_occurred.connect(self.on_scan_error)
        self.recovery_thread.finished.connect(self.on_thread_finished)
        self.recovery_thread.start()
    
    def cancel_scan(self):
        """Cancel the current scan."""
        if self.recovery_thread and self.recovery_thread.isRunning():
            self.recovery_thread.stop()
            self.recovery_thread.wait()
        
        self.progress_widget.stop_scan()
        self.current_step = 1
        self.stack.setCurrentIndex(self.current_step)
        self.update_navigation()
    
    def on_files_found(self, files):
        """Handle files found during scan."""
        self.found_files = files
        print(f"Files found during scan: {len(files)}")
    
    def on_scan_completed(self):
        """Handle scan completion."""
        print("Scan completed signal received!")
        self.progress_widget.stop_scan()
        
        # Use the files found during scanning
        if hasattr(self, 'found_files'):
            self.results_widget.set_results(self.found_files)
            print(f"Setting results with {len(self.found_files)} files")
        else:
            self.results_widget.set_results([])
            print("No files found to display")
        
        self.current_step = 3
        self.stack.setCurrentIndex(self.current_step)
        self.update_navigation()
        print(f"UI updated to step {self.current_step}")
    
    def on_thread_finished(self):
        """Handle thread finished."""
        print("Recovery thread finished")
    
    def on_scan_error(self, error):
        """Handle scan error."""
        self.progress_widget.stop_scan()
        print(f"Scan error: {error}")
        # Show error dialog
        self.current_step = 1
        self.stack.setCurrentIndex(self.current_step)
        self.update_navigation()
    
    def update_sidebar_hardware(self, stats):
        """Update sidebar hardware monitoring display."""
        try:
            # Update CPU stats
            cpu_percent = stats.get('cpu_percent', 0.0)
            cpu_temp = stats.get('cpu_temp', 0.0)
            self.sidebar_cpu_usage.setText(f"🔧 CPU: {cpu_percent:.1f}%")
            
            if cpu_temp > 0:
                temp_color = self._get_temp_color(cpu_temp, 70, 85)
                self.sidebar_cpu_temp.setText(f"<span style='color: {temp_color}'>CPU temp: {cpu_temp:.1f}°C</span>")
            else:
                self.sidebar_cpu_temp.setText("CPU temp: N/A")
            
            # Update GPU stats
            gpu_list = stats.get('gpus', [])
            self._update_sidebar_gpu_display(gpu_list)
            
            # Update memory stats
            memory_percent = stats.get('memory_percent', 0.0)
            self.sidebar_memory_usage.setText(f"💾 RAM: {memory_percent:.1f}%")
            
        except Exception as e:
            print(f"Sidebar hardware display update error: {e}")
    
    def _update_sidebar_gpu_display(self, gpu_list):
        """Update sidebar GPU display."""
        try:
            # If we have a different number of GPUs, recreate the display
            if len(self.sidebar_gpu_labels) != len(gpu_list):
                self._recreate_sidebar_gpu_display(gpu_list)
            
            # Update each GPU's stats
            for i, gpu_info in enumerate(gpu_list):
                if i < len(self.sidebar_gpu_labels):
                    usage_label, temp_label = self.sidebar_gpu_labels[i]
                    
                    # Update usage
                    gpu_name = gpu_info.get('name', f"GPU {i}")[:10]  # Short name for sidebar
                    gpu_usage = gpu_info.get('usage', 0.0)
                    usage_label.setText(f"🎮 {gpu_name}: {gpu_usage:.1f}%")
                    
                    # Update temperature
                    gpu_temp = gpu_info.get('temp', 0.0)
                    if gpu_temp > 0:
                        temp_color = self._get_temp_color(gpu_temp, 75, 90)
                        temp_label.setText(f"<span style='color: {temp_color}'>{gpu_name} temp: {gpu_temp:.1f}°C</span>")
                    else:
                        temp_label.setText(f"{gpu_name} temp: N/A")
                        
        except Exception as e:
            print(f"Sidebar GPU display update error: {e}")
    
    def _recreate_sidebar_gpu_display(self, gpu_list):
        """Recreate sidebar GPU display widgets."""
        try:
            # Clear existing labels
            for usage_label, temp_label in self.sidebar_gpu_labels:
                usage_label.deleteLater()
                temp_label.deleteLater()
            self.sidebar_gpu_labels.clear()
            
            # Create new labels for each GPU
            for i, gpu_info in enumerate(gpu_list):
                usage_label = QLabel(f"GPU {i}: 0%")
                usage_label.setStyleSheet("color: rgba(255, 255, 255, 0.9); font-size: 12px; margin: 2px 0;")
                self.sidebar_gpu_layout.addWidget(usage_label)
                
                temp_label = QLabel(f"GPU {i} temp: N/A")
                temp_label.setStyleSheet("color: rgba(255, 255, 255, 0.7); font-size: 11px; margin: 1px 0;")
                self.sidebar_gpu_layout.addWidget(temp_label)
                
                self.sidebar_gpu_labels.append((usage_label, temp_label))
                
        except Exception as e:
            print(f"Sidebar GPU display recreation error: {e}")
    
    def _get_temp_color(self, temp, warning_threshold, critical_threshold):
        """Get color based on temperature thresholds."""
        if temp >= critical_threshold:
            return "#ff4444"  # Red for critical
        elif temp >= warning_threshold:
            return "#ffaa00"  # Orange for warning
        else:
            return "#44ff44"  # Green for normal


def run_app():
    try:
        # Try to set Qt platform to xcb if not already set
        if 'QT_QPA_PLATFORM' not in os.environ:
            os.environ['QT_QPA_PLATFORM'] = 'xcb'
        
        from PySide6.QtWidgets import QApplication
        app = QApplication(sys.argv)
        
        # Set application properties
        app.setApplicationName("Oopsie Daisy")
        app.setApplicationDisplayName("🐱 Oopsie Daisy - File Recovery")
        app.setApplicationVersion("0.1.0")
        
        window = OopsieDaisyMainWindow()
        window.show()
        
        sys.exit(app.exec())
        
    except Exception as e:
        print(f"Failed to start GUI application: {e}")
        
        # Send crash report for GUI initialization failure
        try:
            from .crash_reporter import CrashReporter
            reporter = CrashReporter()
            reporter.report_crash(
                error_message=f"GUI initialization failed: {str(e)}",
                stack_trace=traceback.format_exc(),
                context={
                    "app_component": "gui_initialization",
                    "user_action": "app_startup",
                    "qt_platform": os.environ.get('QT_QPA_PLATFORM', 'not_set'),
                    "display": os.environ.get('DISPLAY', 'not_set'),
                    "x11_runtime": os.environ.get('XDG_RUNTIME_DIR', 'not_set')
                },
                severity="error"
            )
            print("Crash report sent for GUI initialization failure")
        except Exception as crash_error:
            print(f"Failed to send crash report: {crash_error}")
        
        print("Available Qt platforms:")
        try:
            from PySide6.QtWidgets import QApplication
            temp_app = QApplication([])
            print(f"  - {temp_app.platformName()}")
            temp_app.quit()
        except:
            pass
        
        print("\nTrying alternative platforms...")
        
        # Try alternative platforms
        alternative_platforms = ['wayland', 'offscreen', 'minimal']
        for platform in alternative_platforms:
            try:
                print(f"Trying platform: {platform}")
                os.environ['QT_QPA_PLATFORM'] = platform
                
                from PySide6.QtWidgets import QApplication
                app = QApplication(sys.argv)
                app.setApplicationName("Oopsie Daisy")
                app.setApplicationDisplayName("🐱 Oopsie Daisy - File Recovery")
                app.setApplicationVersion("0.1.0")
                
                window = OopsieDaisyMainWindow()
                window.show()
                
                sys.exit(app.exec())
                
            except Exception as platform_error:
                print(f"Platform {platform} failed: {platform_error}")
                # Send crash report for each platform failure
                try:
                    from .crash_reporter import CrashReporter
                    reporter = CrashReporter()
                    reporter.report_crash(
                        error_message=f"Qt platform '{platform}' failed: {str(platform_error)}",
                        stack_trace=traceback.format_exc(),
                        context={
                            "app_component": "qt_platform_fallback",
                            "user_action": "app_startup",
                            "qt_platform": platform,
                            "display": os.environ.get('DISPLAY', 'not_set')
                        },
                        severity="warning"
                    )
                except:
                    pass
                continue
        
        print("All GUI platforms failed. Starting in console mode...")
        # Send crash report for complete GUI failure
        try:
            from .crash_reporter import CrashReporter
            reporter = CrashReporter()
            reporter.report_crash(
                error_message="All GUI platforms failed, falling back to console mode",
                stack_trace="GUI initialization completely failed",
                context={
                    "app_component": "gui_fallback",
                    "user_action": "app_startup",
                    "fallback_mode": "console"
                },
                severity="warning"
            )
            print("Crash report sent for GUI fallback to console mode")
        except Exception as crash_error:
            print(f"Failed to send crash report: {crash_error}")
        
        # Fallback to console mode
        from .recovery_wizard import RecoveryWizard
        wizard = RecoveryWizard()
        wizard.run_console_mode()