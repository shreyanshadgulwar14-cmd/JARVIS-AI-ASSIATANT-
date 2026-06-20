"""
J.A.R.V.I.S. 3D HOLOGRAPHIC VIEWER v1.0
Iron Man Movie-Style 3D Model Viewer
Rotating Hologram | Exploded Views | Component Analysis | Blueprint Mode
"""

import sys
import math
import json
import os
import random
from pathlib import Path
from datetime import datetime

try:
    from PyQt6.QtWidgets import (
        QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
        QPushButton, QSlider, QGroupBox, QComboBox, QTextEdit,
        QSplitter, QFrame, QProgressBar, QApplication
    )
    from PyQt6.QtCore import Qt, QTimer, QPointF, QRectF, pyqtSignal
    from PyQt6.QtGui import (
        QPainter, QColor, QFont, QPen, QBrush, QLinearGradient,
        QRadialGradient, QPainterPath, QPolygonF, QTransform
    )
    HAS_PYQT6 = True
except ImportError:
    HAS_PYQT6 = False
    print("PyQt6 not installed. Run: pip install PyQt6")
    sys.exit(1)

try:
    from PyQt6.QtOpenGLWidgets import QOpenGLWidget
    from OpenGL.GL import *
    from OpenGL.GLU import *
    HAS_OPENGL = True
except:
    HAS_OPENGL = False
    print("PyOpenGL not installed. Using software 3D rendering.")
    HAS_OPENGL = False


# Color Theme - Iron Man HUD
class HUDColor:
    CYAN = QColor(0, 255, 255)
    BLUE = QColor(0, 150, 255)
    DARK_BLUE = QColor(0, 100, 200)
    LIGHT_BLUE = QColor(100, 200, 255)
    WHITE = QColor(255, 255, 255)
    RED = QColor(255, 50, 50)
    ORANGE = QColor(255, 150, 50)
    GREEN = QColor(0, 255, 100)
    TRANSPARENT = QColor(0, 255, 255, 50)
    BG_DARK = QColor(5, 10, 20)
    BG_MEDIUM = QColor(10, 20, 40)


class Component3D:
    """Represents a 3D component of a model"""
    def __init__(self, name, vertices, faces, color=HUDColor.CYAN, description=""):
        self.name = name
        self.vertices = vertices  # List of (x, y, z) tuples
        self.faces = faces  # List of vertex indices
        self.color = color
        self.description = description
        self.rotation_x = 0
        self.rotation_y = 0
        self.rotation_z = 0
        self.position = [0, 0, 0]  # Offset for exploded view
        self.visible = True
        self.selected = False
        self.file_path = None  # For loaded external models


class IronManSuitModel:
    """Pre-defined Iron Man suit 3D model"""
    
    @staticmethod
    def create_mark_lxxxv():
        """Create Mark LXXXV (85) suit components"""
        components = []
        
        # CHEST ARC REACTOR
        chest_vertices = [
            # Outer ring
            (-0.3, 0.2, 0.15), (0.3, 0.2, 0.15),
            (0.4, 0, 0.15), (0.3, -0.2, 0.15),
            (-0.3, -0.2, 0.15), (-0.4, 0, 0.15),
            # Inner ring
            (-0.15, 0.1, 0.2), (0.15, 0.1, 0.2),
            (0.2, 0, 0.2), (0.15, -0.1, 0.2),
            (-0.15, -0.1, 0.2), (-0.2, 0, 0.2),
            # Center
            (0, 0, 0.25)
        ]
        chest_faces = [
            [0, 1, 7, 6], [1, 2, 8, 7], [2, 3, 9, 8],
            [3, 4, 10, 9], [4, 5, 11, 10], [5, 0, 6, 11],
            [6, 7, 12], [7, 8, 12], [8, 9, 12],
            [9, 10, 12], [10, 11, 12], [11, 6, 12]
        ]
        components.append(Component3D(
            "Arc Reactor", chest_vertices, chest_faces,
            QColor(100, 200, 255),
            "Uni-Beam Arc Reactor\nOutput: 12 Gigajoules/sec\nElement: Vibranium-core\nStatus: ONLINE"
        ))
        
        # HEAD/HELMET
        head_vertices = [
            (-0.2, 0.6, 0), (0.2, 0.6, 0),
            (0.25, 0.4, 0.1), (0.25, 0.2, 0.1),
            (0.2, 0.05, 0.05), (0, 0, 0.05),
            (-0.2, 0.05, 0.05), (-0.25, 0.2, 0.1),
            (-0.25, 0.4, 0.1),
            # Eyes
            (-0.15, 0.35, 0.15), (-0.05, 0.35, 0.15),
            (0.05, 0.35, 0.15), (0.15, 0.35, 0.15)
        ]
        head_faces = [
            [0, 1, 2], [0, 2, 8], [0, 8, 7], [0, 7, 6],
            [1, 3, 2], [2, 3, 4], [2, 4, 5], [2, 5, 6],
            [6, 5, 4], [6, 4, 7], [7, 4, 3], [7, 3, 8],
            [9, 10], [11, 12]  # Eyes
        ]
        components.append(Component3D(
            "Helmet", head_vertices, head_faces,
            QColor(200, 50, 50),
            "Neural-Linked Helmet\nHUD System: ACTIVE\nAI Interface: J.A.R.V.I.S.\nSensors: Full Spectrum"
        ))
        
        # LEFT ARM
        left_arm_vertices = [
            (-0.5, 0.3, 0), (-0.4, 0.3, 0),
            (-0.4, 0.1, 0), (-0.5, 0.1, 0),
            (-0.55, 0.35, 0.05), (-0.35, 0.35, 0.05),
            (-0.35, 0.05, 0.05), (-0.55, 0.05, 0.05),
            (-0.45, 0.2, 0.1)
        ]
        left_arm_faces = [
            [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6],
            [3, 0, 4, 7], [0, 1, 8], [1, 2, 8],
            [2, 3, 8], [3, 0, 8]
        ]
        components.append(Component3D(
            "Left Arm", left_arm_vertices, left_arm_faces,
            QColor(180, 40, 40),
            "Left Arm Assembly\nRepulsor: ONLINE\nMicro-missiles: 12\nStrength: 50 Tons"
        ))
        
        # RIGHT ARM
        right_arm_vertices = [
            (0.4, 0.3, 0), (0.5, 0.3, 0),
            (0.5, 0.1, 0), (0.4, 0.1, 0),
            (0.35, 0.35, 0.05), (0.55, 0.35, 0.05),
            (0.55, 0.05, 0.05), (0.35, 0.05, 0.05),
            (0.45, 0.2, 0.1)
        ]
        right_arm_faces = [
            [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6],
            [3, 0, 4, 7], [0, 1, 8], [1, 2, 8],
            [2, 3, 8], [3, 0, 8]
        ]
        components.append(Component3D(
            "Right Arm", right_arm_vertices, right_arm_faces,
            QColor(180, 40, 40),
            "Right Arm Assembly\nRepulsor: ONLINE\nMicro-missiles: 12\nStrength: 50 Tons"
        ))
        
        # TORSO
        torso_vertices = [
            (-0.35, 0.2, 0), (0.35, 0.2, 0),
            (0.35, -0.3, 0), (-0.35, -0.3, 0),
            (-0.4, 0.25, 0.1), (0.4, 0.25, 0.1),
            (0.4, -0.35, 0.1), (-0.4, -0.35, 0.1)
        ]
        torso_faces = [
            [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6],
            [3, 0, 4, 7], [0, 1, 2, 3], [4, 5, 6, 7]
        ]
        components.append(Component3D(
            "Torso", torso_vertices, torso_faces,
            QColor(160, 35, 35),
            "Main Torso Assembly\nArmor: Gold-Titanium\nFlight Stabilizers: ACTIVE\nLife Support: NOMINAL"
        ))
        
        # LEFT LEG
        left_leg_vertices = [
            (-0.3, -0.35, 0), (-0.1, -0.35, 0),
            (-0.1, -0.8, 0), (-0.3, -0.8, 0),
            (-0.35, -0.35, 0.1), (-0.05, -0.35, 0.1),
            (-0.05, -0.8, 0.1), (-0.35, -0.8, 0.1)
        ]
        left_leg_faces = [
            [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6],
            [3, 0, 4, 7], [0, 1, 2, 3], [4, 5, 6, 7]
        ]
        components.append(Component3D(
            "Left Leg", left_leg_vertices, left_leg_faces,
            QColor(150, 30, 30),
            "Left Leg Assembly\nThrusters: ONLINE\nHydraulics: ACTIVE\nGround Pressure: 500 PSI"
        ))
        
        # RIGHT LEG
        right_leg_vertices = [
            (0.1, -0.35, 0), (0.3, -0.35, 0),
            (0.3, -0.8, 0), (0.1, -0.8, 0),
            (0.05, -0.35, 0.1), (0.35, -0.35, 0.1),
            (0.35, -0.8, 0.1), (0.05, -0.8, 0.1)
        ]
        right_leg_faces = [
            [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6],
            [3, 0, 4, 7], [0, 1, 2, 3], [4, 5, 6, 7]
        ]
        components.append(Component3D(
            "Right Leg", right_leg_vertices, right_leg_faces,
            QColor(150, 30, 30),
            "Right Leg Assembly\nThrusters: ONLINE\nHydraulics: ACTIVE\nGround Pressure: 500 PSI"
        ))
        
        # BACK THRUSTERS
        back_vertices = [
            (-0.2, 0.1, -0.15), (0.2, 0.1, -0.15),
            (0.2, -0.2, -0.15), (-0.2, -0.2, -0.15),
            (-0.25, 0.15, -0.2), (0.25, 0.15, -0.2),
            (0.25, -0.25, -0.2), (-0.25, -0.25, -0.2),
            (0, -0.05, -0.25)
        ]
        back_faces = [
            [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6],
            [3, 0, 4, 7], [0, 1, 8], [1, 2, 8],
            [2, 3, 8], [3, 0, 8]
        ]
        components.append(Component3D(
            "Back Thrusters", back_vertices, back_faces,
            QColor(100, 150, 255),
            "Flight Thruster System\nMain Thrust: 500,000 lbs\nVector Control: 360 deg\nFuel: Nuclear"
        ))
        
        return components


class Model3DLoader:
    """Load 3D models from various file formats"""
    
    @staticmethod
    def load_obj_file(file_path):
        """Load Wavefront OBJ file"""
        vertices = []
        faces = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('v '):
                        # Vertex position
                        parts = line.split()
                        if len(parts) >= 4:
                            x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                            vertices.append((x, y, z))
                    elif line.startswith('f '):
                        # Face definition
                        parts = line.split()
                        face_indices = []
                        for part in parts[1:]:
                            # OBJ format: v/vt/vn or v//vn or v/vt or v
                            idx = part.split('/')[0]
                            if idx:
                                face_indices.append(int(idx) - 1)  # OBJ is 1-indexed
                        if len(face_indices) >= 3:
                            faces.append(face_indices)
            
            if vertices and faces:
                # Normalize vertices to fit in view
                vertices = Model3DLoader._normalize_vertices(vertices)
                return vertices, faces
        except Exception as e:
            print(f"Error loading OBJ file: {e}")
        
        return None, None
    
    @staticmethod
    def load_stl_file(file_path):
        """Load STL file (ASCII format)"""
        vertices = []
        faces = []
        vertex_index = 0
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                current_face = []
                for line in f:
                    line = line.strip()
                    if line.startswith('vertex '):
                        parts = line.split()
                        if len(parts) >= 4:
                            x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                            vertices.append((x, y, z))
                            current_face.append(vertex_index)
                            vertex_index += 1
                    elif line.startswith('endloop'):
                        if len(current_face) >= 3:
                            faces.append(current_face)
                        current_face = []
            
            if vertices and faces:
                vertices = Model3DLoader._normalize_vertices(vertices)
                return vertices, faces
        except Exception as e:
            print(f"Error loading STL file: {e}")
        
        return None, None
    
    @staticmethod
    def load_ply_file(file_path):
        """Load PLY file (ASCII format)"""
        vertices = []
        faces = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                header_end = False
                num_vertices = 0
                num_faces = 0
                
                for line in f:
                    line = line.strip()
                    
                    if not header_end:
                        if line.startswith('element vertex'):
                            num_vertices = int(line.split()[-1])
                        elif line.startswith('element face'):
                            num_faces = int(line.split()[-1])
                        elif line == 'end_header':
                            header_end = True
                            continue
                    else:
                        if len(vertices) < num_vertices:
                            parts = line.split()
                            if len(parts) >= 3:
                                x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
                                vertices.append((x, y, z))
                        elif len(faces) < num_faces:
                            parts = line.split()
                            if len(parts) >= 4:
                                n_vertices = int(parts[0])
                                face_indices = [int(p) for p in parts[1:n_vertices+1]]
                                faces.append(face_indices)
            
            if vertices and faces:
                vertices = Model3DLoader._normalize_vertices(vertices)
                return vertices, faces
        except Exception as e:
            print(f"Error loading PLY file: {e}")
        
        return None, None
    
    @staticmethod
    def _normalize_vertices(vertices):
        """Normalize vertices to fit in view [-1, 1]"""
        if not vertices:
            return vertices
        
        # Find bounds
        min_x = min(v[0] for v in vertices)
        max_x = max(v[0] for v in vertices)
        min_y = min(v[1] for v in vertices)
        max_y = max(v[1] for v in vertices)
        min_z = min(v[2] for v in vertices)
        max_z = max(v[2] for v in vertices)
        
        # Center
        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2
        center_z = (min_z + max_z) / 2
        
        # Scale
        max_range = max(max_x - min_x, max_y - min_y, max_z - min_z)
        if max_range == 0:
            max_range = 1
        
        scale = 1.5 / max_range  # Scale to fit in view with some padding
        
        # Normalize
        normalized = []
        for x, y, z in vertices:
            nx = (x - center_x) * scale
            ny = (y - center_y) * scale
            nz = (z - center_z) * scale
            normalized.append((nx, ny, nz))
        
        return normalized
    
    @staticmethod
    def load_model(file_path):
        """Auto-detect format and load 3D model"""
        ext = Path(file_path).suffix.lower()
        
        if ext == '.obj':
            return Model3DLoader.load_obj_file(file_path)
        elif ext == '.stl':
            return Model3DLoader.load_stl_file(file_path)
        elif ext == '.ply':
            return Model3DLoader.load_ply_file(file_path)
        else:
            print(f"Unsupported format: {ext}")
            return None, None


class HologramRenderer3D(QWidget):
    """3D Holographic Display Widget"""
    
    component_selected = pyqtSignal(int)  # Index of selected component
    
    def __init__(self):
        super().__init__()
        self.components = IronManSuitModel.create_mark_lxxxv()
        self.rotation_y = 0
        self.rotation_x = 15
        self.zoom = 1.0
        self.exploded_amount = 0
        self.show_wireframe = True
        self.show_solid = True
        self.selected_component = -1
        self.auto_rotate = True
        self.blueprint_mode = False
        
        # Animation timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.animate)
        self.timer.start(16)  # 60 FPS
        
        self.setMinimumSize(600, 600)
    
    def animate(self):
        if self.auto_rotate:
            self.rotation_y += 0.5
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Background
        painter.fillRect(self.rect(), HUDColor.BG_DARK)
        
        # Draw holographic effect
        self._draw_hologram_base(painter)
        
        # Draw 3D components
        for idx, component in enumerate(self.components):
            if component.visible:
                self._draw_component_3d(painter, component, idx)
        
        # Draw grid
        self._draw_grid(painter)
        
        # Draw HUD elements
        self._draw_hud_overlay(painter)
    
    def _draw_hologram_base(self, painter):
        """Draw holographic projection base"""
        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2 + 100
        
        # Hologram cone
        painter.save()
        gradient = QRadialGradient(cx, cy, 0, cx, cy, 200)
        gradient.setColorAt(0, QColor(0, 255, 255, 30))
        gradient.setColorAt(0.5, QColor(0, 255, 255, 15))
        gradient.setColorAt(1, QColor(0, 255, 255, 0))
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(QPen(HUDColor.CYAN, 1, Qt.PenStyle.DashLine))
        
        cone = QPainterPath()
        cone.moveTo(cx - 150, cy)
        cone.lineTo(cx, cy - 350)
        cone.lineTo(cx + 150, cy)
        cone.closeSubpath()
        painter.drawPath(cone)
        painter.restore()
    
    def _draw_component_3d(self, painter, component, idx):
        """Draw a 3D component with rotation"""
        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        
        # Apply exploded view offset
        offset_multiplier = self.exploded_amount * 0.5
        
        # Project 3D to 2D
        projected = []
        for vertex in component.vertices:
            x, y, z = vertex
            
            # Apply rotation
            x, y, z = self._rotate_point(x, y, z)
            
            # Apply exploded offset
            x += component.position[0] * offset_multiplier
            y += component.position[1] * offset_multiplier
            z += component.position[2] * offset_multiplier
            
            # Project to 2D
            scale = self.zoom * 250 / (z + 3)
            px = cx + x * scale
            py = cy - y * scale
            projected.append((px, py, z))
        
        # Draw faces
        if self.show_solid:
            for face in component.faces:
                if len(face) >= 3:
                    points = [QPointF(projected[i][0], projected[i][1]) for i in face]
                    avg_z = sum(projected[i][2] for i in face) / len(face)
                    
                    painter.save()
                    color = component.color
                    alpha = 100 if idx == self.selected_component else 40
                    color.setAlpha(alpha)
                    painter.setBrush(QBrush(color))
                    painter.setPen(QPen(component.color, 1))
                    painter.drawPolygon(QPolygonF(points))
                    painter.restore()
        
        # Draw wireframe
        if self.show_wireframe:
            for face in component.faces:
                if len(face) >= 2:
                    points = [QPointF(projected[i][0], projected[i][1]) for i in face]
                    
                    painter.save()
                    pen = QPen(component.color, 2 if idx == self.selected_component else 1)
                    if self.blueprint_mode:
                        pen.setColor(HUDColor.WHITE)
                    painter.setPen(pen)
                    
                    if len(points) == 2:
                        painter.drawLine(points[0], points[1])
                    else:
                        painter.drawPolygon(QPolygonF(points))
                    painter.restore()
    
    def _rotate_point(self, x, y, z):
        """Apply rotation to 3D point"""
        # Rotate around Y axis
        rad_y = math.radians(self.rotation_y)
        x1 = x * math.cos(rad_y) - z * math.sin(rad_y)
        z1 = x * math.sin(rad_y) + z * math.cos(rad_y)
        
        # Rotate around X axis
        rad_x = math.radians(self.rotation_x)
        y1 = y * math.cos(rad_x) - z1 * math.sin(rad_x)
        z2 = y * math.sin(rad_x) + z1 * math.cos(rad_x)
        
        return x1, y1, z2
    
    def _draw_grid(self, painter):
        """Draw holographic grid"""
        painter.save()
        painter.setPen(QPen(HUDColor.CYAN, 1, Qt.PenStyle.DotLine))
        painter.setOpacity(0.2)
        
        w, h = self.width(), self.height()
        
        # Horizontal lines
        for y in range(0, h, 30):
            painter.drawLine(0, y, w, y)
        
        # Vertical lines
        for x in range(0, w, 30):
            painter.drawLine(x, 0, x, h)
        
        painter.restore()
    
    def _draw_hud_overlay(self, painter):
        """Draw HUD overlay elements"""
        w, h = self.width(), self.height()
        
        # Title
        painter.save()
        painter.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
        painter.setPen(HUDColor.CYAN)
        painter.drawText(20, 30, "MARK LXXXV (85) - HOLOGRAPHIC DISPLAY")
        painter.restore()
        
        # Status indicators
        painter.save()
        painter.setFont(QFont("Courier New", 10))
        y_pos = 50
        for text in ["ROTATION: ACTIVE", "RENDER: WIREFRAME+SOLID", 
                     f"ZOOM: {self.zoom:.1f}x", f"EXPLODED: {self.exploded_amount:.0%}"]:
            painter.setPen(HUDColor.GREEN)
            painter.drawText(20, y_pos, text)
            y_pos += 18
        painter.restore()
        
        # Component list
        if self.selected_component >= 0:
            comp = self.components[self.selected_component]
            painter.save()
            painter.setFont(QFont("Courier New", 11, QFont.Weight.Bold))
            painter.setPen(comp.color)
            painter.drawText(20, h - 100, f"SELECTED: {comp.name.upper()}")
            painter.setFont(QFont("Courier New", 9))
            painter.setPen(HUDColor.LIGHT_BLUE)
            painter.drawText(20, h - 80, comp.description)
            painter.restore()
        
        # Rotation controls hint
        painter.save()
        painter.setFont(QFont("Courier New", 9))
        painter.setPen(HUDColor.ORANGE)
        painter.drawText(w - 200, h - 20, "DRAG to rotate | SCROLL to zoom")
        painter.restore()
    
    def mousePressEvent(self, event):
        self.last_mouse_pos = event.position()
    
    def mouseMoveEvent(self, event):
        if hasattr(self, 'last_mouse_pos'):
            delta = event.position() - self.last_mouse_pos
            self.rotation_y += delta.x() * 0.5
            self.rotation_x += delta.y() * 0.5
            self.rotation_x = max(-90, min(90, self.rotation_x))
            self.last_mouse_pos = event.position()
    
    def wheelEvent(self, event):
        delta = event.angleDelta().y() / 1000
        self.zoom = max(0.5, min(3.0, self.zoom + delta))
    
    def mouseDoubleClickEvent(self, event):
        # Find closest component
        pos = event.position()
        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        
        # Simple distance-based selection
        min_dist = float('inf')
        selected = -1
        for idx, component in enumerate(self.components):
            # Approximate center position
            comp_x = cx + component.position[0] * self.exploded_amount * 0.5
            comp_y = cy - component.position[1] * self.exploded_amount * 0.5
            dist = math.sqrt((pos.x() - comp_x)**2 + (pos.y() - comp_y)**2)
            if dist < min_dist:
                min_dist = dist
                selected = idx
        
        if selected != self.selected_component:
            self.selected_component = selected
            self.component_selected.emit(selected)
            self.update()


class ComponentInfoPanel(QFrame):
    """Component information display panel"""
    
    def __init__(self):
        super().__init__()
        self.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(0, 20, 40, 200),
                    stop:1 rgba(0, 10, 20, 220));
                border: 2px solid #00ffff;
                border-radius: 10px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # Title
        self.title = QLabel("COMPONENT DETAILS")
        self.title.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
        self.title.setStyleSheet("color: #00ffff;")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title)
        
        # Component name
        self.name_label = QLabel("Select a component")
        self.name_label.setFont(QFont("Courier New", 16, QFont.Weight.Bold))
        self.name_label.setStyleSheet("color: #00ff88;")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.name_label)
        
        # Separator
        sep = QFrame()
        sep.setStyleSheet("background: #00ffff; max-height: 2px;")
        layout.addWidget(sep)
        
        # Description
        self.description = QTextEdit()
        self.description.setFont(QFont("Courier New", 11))
        self.description.setStyleSheet("""
            QTextEdit {
                background: transparent;
                color: #66ddff;
                border: none;
            }
        """)
        self.description.setReadOnly(True)
        layout.addWidget(self.description)
        
        # Stats
        self.stats_group = QGroupBox("SYSTEM STATUS")
        self.stats_group.setStyleSheet("""
            QGroupBox {
                color: #00ffff;
                font-weight: bold;
                border: 1px solid #00ffff;
                border-radius: 5px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        stats_layout = QVBoxLayout()
        
        self.status_labels = {}
        for key in ["Armor", "Power", "Weapons", "Flight", "AI"]:
            label = QLabel(f"{key}: ---")
            label.setFont(QFont("Courier New", 10))
            label.setStyleSheet("color: #66ddff;")
            stats_layout.addWidget(label)
            self.status_labels[key] = label
        
        self.stats_group.setLayout(stats_layout)
        layout.addWidget(self.stats_group)
        
        # Progress bars
        self.progress_group = QGroupBox("DIAGNOSTICS")
        self.progress_group.setStyleSheet("""
            QGroupBox {
                color: #00ffff;
                font-weight: bold;
                border: 1px solid #00ffff;
                border-radius: 5px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        progress_layout = QVBoxLayout()
        
        self.progress_bars = {}
        for key in ["Integrity", "Energy", "Temp", "Performance"]:
            label = QLabel(key)
            label.setFont(QFont("Courier New", 9))
            label.setStyleSheet("color: #66ddff;")
            progress_layout.addWidget(label)
            
            bar = QProgressBar()
            bar.setMaximum(100)
            bar.setValue(0)
            bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #00ffff;
                    border-radius: 3px;
                    text-align: center;
                    color: #00ffff;
                }
                QProgressBar::chunk {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #00ffff, stop:1 #0088ff);
                }
            """)
            progress_layout.addWidget(bar)
            self.progress_bars[key] = bar
        
        self.progress_group.setLayout(progress_layout)
        layout.addWidget(self.progress_group)
    
    def update_component(self, component, index):
        """Update display with selected component"""
        self.name_label.setText(component.name.upper())
        self.description.setText(component.description)
        
        # Update status
        import random
        for key in self.status_labels:
            status = random.choice(["ONLINE", "NOMINAL", "ACTIVE", "READY"])
            self.status_labels[key].setText(f"{key}: {status}")
            self.status_labels[key].setStyleSheet("color: #00ff88;")
        
        # Update progress bars
        self.progress_bars["Integrity"].setValue(random.randint(85, 100))
        self.progress_bars["Energy"].setValue(random.randint(70, 100))
        self.progress_bars["Temp"].setValue(random.randint(60, 85))
        self.progress_bars["Performance"].setValue(random.randint(90, 100))


class HolographicViewer3DWindow(QMainWindow):
    """Main 3D Holographic Viewer Window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. 3D Holographic Viewer - Mark LXXXV")
        self.setGeometry(100, 100, 1400, 900)
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #050a14, stop:0.5 #0a1428, stop:1 #050a14);
            }
        """)
        
        # Main widget
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # Center - 3D View (create first so other panels can reference it)
        self.viewer = HologramRenderer3D()
        self.viewer.component_selected.connect(self._on_component_selected)
        
        # Left panel - Controls
        left_panel = self._create_controls_panel()
        main_layout.addWidget(left_panel, 1)
        
        main_layout.addWidget(self.viewer, 3)
        
        # Right panel - Info
        self.info_panel = ComponentInfoPanel()
        main_layout.addWidget(self.info_panel, 1)
        
        # Animation timer for diagnostics
        self.diag_timer = QTimer()
        self.diag_timer.timeout.connect(self._update_diagnostics)
        self.diag_timer.start(2000)
    
    def _create_controls_panel(self):
        """Create controls panel"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(0, 20, 40, 200),
                    stop:1 rgba(0, 10, 20, 220));
                border: 2px solid #00ffff;
                border-radius: 10px;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)
        
        # Title
        title = QLabel("HOLOGRAPHIC CONTROLS")
        title.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #00ffff;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # View Mode
        view_group = QGroupBox("VIEW MODE")
        view_group.setStyleSheet(self._group_style())
        view_layout = QVBoxLayout()
        
        self.view_combo = QComboBox()
        self.view_combo.addItems(["Full Suit", "Upper Body", "Lower Body", 
                                  "Helmet Only", "Weapons System", "Propulsion"])
        self.view_combo.setStyleSheet(self._combo_style())
        self.view_combo.currentTextChanged.connect(self._on_view_changed)
        view_layout.addWidget(self.view_combo)
        
        view_group.setLayout(view_layout)
        layout.addWidget(view_group)
        
        # Display Options
        display_group = QGroupBox("DISPLAY OPTIONS")
        display_group.setStyleSheet(self._group_style())
        display_layout = QVBoxLayout()
        
        self.wireframe_btn = QPushButton("Toggle Wireframe")
        self.wireframe_btn.setStyleSheet(self._button_style("#00ffff"))
        self.wireframe_btn.clicked.connect(lambda: self._toggle_option('wireframe'))
        display_layout.addWidget(self.wireframe_btn)
        
        self.solid_btn = QPushButton("Toggle Solid")
        self.solid_btn.setStyleSheet(self._button_style("#00ff88"))
        self.solid_btn.clicked.connect(lambda: self._toggle_option('solid'))
        display_layout.addWidget(self.solid_btn)
        
        self.blueprint_btn = QPushButton("Toggle Blueprint")
        self.blueprint_btn.setStyleSheet(self._button_style("#ff8800"))
        self.blueprint_btn.clicked.connect(lambda: self._toggle_option('blueprint'))
        display_layout.addWidget(self.blueprint_btn)
        
        display_group.setLayout(display_layout)
        layout.addWidget(display_group)
        
        # Animation Controls
        anim_group = QGroupBox("ANIMATION")
        anim_group.setStyleSheet(self._group_style())
        anim_layout = QVBoxLayout()
        
        self.rotate_btn = QPushButton("Auto-Rotate: ON")
        self.rotate_btn.setStyleSheet(self._button_style("#00ffff"))
        self.rotate_btn.clicked.connect(self._toggle_rotation)
        anim_layout.addWidget(self.rotate_btn)
        
        # Exploded view slider
        exploded_label = QLabel("Exploded View")
        exploded_label.setStyleSheet("color: #66ddff; font-weight: bold;")
        anim_layout.addWidget(exploded_label)
        
        self.exploded_slider = QSlider(Qt.Orientation.Horizontal)
        self.exploded_slider.setRange(0, 100)
        self.exploded_slider.setValue(0)
        self.exploded_slider.setStyleSheet(self._slider_style())
        self.exploded_slider.valueChanged.connect(self._on_exploded_changed)
        anim_layout.addWidget(self.exploded_slider)
        
        # Zoom slider
        zoom_label = QLabel("Zoom Level")
        zoom_label.setStyleSheet("color: #66ddff; font-weight: bold;")
        anim_layout.addWidget(zoom_label)
        
        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(50, 300)
        self.zoom_slider.setValue(100)
        self.zoom_slider.setStyleSheet(self._slider_style())
        self.zoom_slider.valueChanged.connect(self._on_zoom_changed)
        anim_layout.addWidget(self.zoom_slider)
        
        anim_group.setLayout(anim_layout)
        layout.addWidget(anim_group)
        
        # Components list
        comp_group = QGroupBox("COMPONENTS")
        comp_group.setStyleSheet(self._group_style())
        comp_layout = QVBoxLayout()
        
        self.comp_list = QComboBox()
        self.comp_list.addItems([comp.name for comp in self.viewer.components])
        self.comp_list.setStyleSheet(self._combo_style())
        self.comp_list.currentIndexChanged.connect(self._on_component_combo_changed)
        comp_layout.addWidget(self.comp_list)
        
        self.comp_visibility = {}
        for idx, comp in enumerate(self.viewer.components):
            btn = QPushButton(f"Hide {comp.name}")
            btn.setStyleSheet(self._button_style("#ff5555"))
            btn.clicked.connect(lambda checked, i=idx: self._toggle_component_visibility(i))
            comp_layout.addWidget(btn)
            self.comp_visibility[idx] = True
        
        comp_group.setLayout(comp_layout)
        layout.addWidget(comp_group)
        
        # Reset button
        reset_btn = QPushButton("RESET VIEW")
        reset_btn.setStyleSheet(self._button_style("#ff8800", True))
        reset_btn.clicked.connect(self._reset_view)
        layout.addWidget(reset_btn)
        
        # Load 3D Model button
        load_btn = QPushButton("LOAD 3D MODEL")
        load_btn.setStyleSheet(self._button_style("#00ff88", True))
        load_btn.clicked.connect(self._load_external_model)
        layout.addWidget(load_btn)
        
        # Recent models
        recent_group = QGroupBox("LOADED MODELS")
        recent_group.setStyleSheet(self._group_style())
        recent_layout = QVBoxLayout()
        
        self.loaded_models_list = QComboBox()
        self.loaded_models_list.addItem("Iron Man Mark LXXXV (Default)")
        self.loaded_models_list.setStyleSheet(self._combo_style())
        self.loaded_models_list.currentIndexChanged.connect(self._switch_loaded_model)
        recent_layout.addWidget(self.loaded_models_list)
        
        self.remove_model_btn = QPushButton("Remove Selected Model")
        self.remove_model_btn.setStyleSheet(self._button_style("#ff5555"))
        self.remove_model_btn.clicked.connect(self._remove_loaded_model)
        self.remove_model_btn.setEnabled(False)
        recent_layout.addWidget(self.remove_model_btn)
        
        recent_group.setLayout(recent_layout)
        layout.addWidget(recent_group)
        
        layout.addStretch()
        
        return panel
    
    def _on_component_selected(self, index):
        """Handle component selection"""
        if index >= 0 and index < len(self.viewer.components):
            component = self.viewer.components[index]
            self.info_panel.update_component(component, index)
            self.comp_list.setCurrentIndex(index)
    
    def _on_view_changed(self, view):
        """Change view preset"""
        # Could implement preset views here
        pass
    
    def _toggle_option(self, option):
        """Toggle display option"""
        if option == 'wireframe':
            self.viewer.show_wireframe = not self.viewer.show_wireframe
        elif option == 'solid':
            self.viewer.show_solid = not self.viewer.show_solid
        elif option == 'blueprint':
            self.viewer.blueprint_mode = not self.viewer.blueprint_mode
        self.viewer.update()
    
    def _toggle_rotation(self):
        """Toggle auto-rotation"""
        self.viewer.auto_rotate = not self.viewer.auto_rotate
        self.rotate_btn.setText(f"Auto-Rotate: {'ON' if self.viewer.auto_rotate else 'OFF'}")
    
    def _on_exploded_changed(self, value):
        """Update exploded view amount"""
        self.viewer.exploded_amount = value / 100
        self.viewer.update()
    
    def _on_zoom_changed(self, value):
        """Update zoom level"""
        self.viewer.zoom = value / 100
        self.viewer.update()
    
    def _toggle_component_visibility(self, index):
        """Toggle component visibility"""
        self.viewer.components[index].visible = not self.viewer.components[index].visible
        self.comp_visibility[index] = self.viewer.components[index].visible
    
    def _on_component_combo_changed(self, index):
        """Select component from combo box"""
        self.viewer.selected_component = index
        self._on_component_selected(index)
        self.viewer.update()
    
    def _reset_view(self):
        """Reset view to default"""
        self.viewer.rotation_x = 15
        self.viewer.rotation_y = 0
        self.viewer.zoom = 1.0
        self.viewer.exploded_amount = 0
        self.exploded_slider.setValue(0)
        self.zoom_slider.setValue(100)
        self.viewer.auto_rotate = True
        self.rotate_btn.setText("Auto-Rotate: ON")
        self.viewer.selected_component = -1
        self.viewer.update()
    
    def _load_external_model(self):
        """Load external 3D model from file"""
        from PyQt6.QtWidgets import QFileDialog
        
        # Get Downloads folder
        downloads_path = Path.home() / "Downloads"
        if not downloads_path.exists():
            downloads_path = Path.home()
        
        # Open file dialog
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Load 3D Model",
            str(downloads_path),
            "3D Files (*.obj *.stl *.ply);;All Files (*.*)"
        )
        
        if file_path:
            self._load_model_file(file_path)
    
    def _load_model_file(self, file_path):
        """Load and display a 3D model file"""
        try:
            # Load the model
            vertices, faces = Model3DLoader.load_model(file_path)
            
            if vertices and faces:
                # Create component
                file_name = Path(file_path).stem
                color = QColor(
                    random.randint(50, 255),
                    random.randint(50, 255),
                    random.randint(50, 255)
                )
                
                component = Component3D(
                    file_name,
                    vertices,
                    faces,
                    color,
                    f"Loaded Model: {file_name}\nFile: {Path(file_path).name}\nVertices: {len(vertices)}\nFaces: {len(faces)}\nStatus: LOADED"
                )
                component.file_path = file_path
                
                # Add to viewer
                self.viewer.components.append(component)
                
                # Add to loaded models list
                display_name = f"{file_name} ({len(vertices)} vertices)"
                self.loaded_models_list.addItem(display_name)
                self.loaded_models_list.setCurrentIndex(len(self.viewer.components) - 1)
                
                # Enable remove button
                self.remove_model_btn.setEnabled(True)
                
                # Select the new component
                self.viewer.selected_component = len(self.viewer.components) - 1
                self._on_component_selected(self.viewer.selected_component)
                self.viewer.update()
                
                # Update component combo
                self.comp_list.addItem(file_name)
                self.comp_list.setCurrentIndex(len(self.viewer.components) - 1)
                
                print(f"Loaded model: {file_name} with {len(vertices)} vertices and {len(faces)} faces")
            else:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.warning(
                    self,
                    "Load Error",
                    f"Failed to load 3D model from:\n{file_path}\n\nSupported formats: OBJ, STL, PLY"
                )
        except Exception as e:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(
                self,
                "Error",
                f"Error loading 3D model:\n{str(e)}"
            )
    
    def _switch_loaded_model(self, index):
        """Switch to a loaded model"""
        if index >= 0 and index < len(self.viewer.components):
            self.viewer.selected_component = index
            self.comp_list.setCurrentIndex(index)
            self._on_component_selected(index)
            self.viewer.update()
    
    def _remove_loaded_model(self):
        """Remove the currently selected loaded model"""
        if self.loaded_models_list.currentIndex() > 0:  # Can't remove default
            index = self.loaded_models_list.currentIndex()
            
            if index < len(self.viewer.components):
                # Remove from viewer
                removed = self.viewer.components.pop(index)
                
                # Remove from lists
                self.loaded_models_list.removeItem(index)
                self.comp_list.removeItem(index)
                
                # Reset selection
                self.viewer.selected_component = -1
                self.loaded_models_list.setCurrentIndex(0)
                
                # Disable remove button if only default remains
                if self.loaded_models_list.count() <= 1:
                    self.remove_model_btn.setEnabled(False)
                
                self.viewer.update()
                print(f"Removed model: {removed.name}")
    
    def _update_diagnostics(self):
        """Update diagnostic progress bars with animation"""
        if hasattr(self, 'info_panel'):
            import random
            for key, bar in self.info_panel.progress_bars.items():
                current = bar.value()
                change = random.randint(-5, 5)
                new_value = max(0, min(100, current + change))
                bar.setValue(new_value)
    
    def _group_style(self):
        return """
            QGroupBox {
                color: #00ffff;
                font-weight: bold;
                border: 1px solid #00ffff;
                border-radius: 5px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """
    
    def _button_style(self, color, big=False):
        size = "padding: 15px; font-size: 12px;" if big else "padding: 8px;"
        return f"""
            QPushButton {{
                {size}
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(0, 50, 100, 150),
                    stop:1 rgba(0, 30, 60, 180));
                color: {color};
                border: 2px solid {color};
                border-radius: 5px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(0, 100, 200, 200),
                    stop:1 rgba(0, 60, 120, 220));
            }}
            QPushButton:pressed {{
                background: rgba(0, 150, 255, 250);
            }}
        """
    
    def _combo_style(self):
        return """
            QComboBox {
                background: rgba(0, 30, 60, 180);
                color: #00ffff;
                border: 2px solid #00ffff;
                border-radius: 5px;
                padding: 8px;
                font-weight: bold;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background: #0a1428;
                color: #00ffff;
                selection-background-color: #00ffff;
            }
        """
    
    def _slider_style(self):
        return """
            QSlider::groove:horizontal {
                border: 1px solid #00ffff;
                height: 8px;
                background: rgba(0, 30, 60, 180);
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #00ffff;
                border: 2px solid #00ffff;
                width: 18px;
                margin: -5px 0;
                border-radius: 9px;
            }
            QSlider::sub-page:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00ffff, stop:1 #0088ff);
                border-radius: 4px;
            }
        """


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Courier New", 10))
    app.setStyle("Fusion")
    
    window = HolographicViewer3DWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
