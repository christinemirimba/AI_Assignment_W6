#!/usr/bin/env python3
"""
Data Flow Diagram Generator for Smart Agriculture IoT System
==========================================================

This script generates visual data flow diagrams for the smart agriculture system
showing how sensor data flows through the AI processing pipeline.

Author: AI Assignment W6
Date: November 2025
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, ConnectionPatch
import numpy as np

class DataFlowDiagramGenerator:
    """Generate data flow diagrams for IoT agriculture system"""
    
    def __init__(self, figsize=(16, 12)):
        self.figsize = figsize
        self.colors = {
            'sensor': '#E3F2FD',
            'processing': '#F3E5F5', 
            'ai': '#E8F5E8',
            'output': '#FFF3E0',
            'storage': '#FFEBEE'
        }
        
    def create_system_overview(self):
        """Create high-level system overview diagram"""
        fig, ax = plt.subplots(1, 1, figsize=self.figsize)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8)
        ax.axis('off')
        
        # Title
        ax.text(5, 7.5, 'Smart Agriculture IoT System - Data Flow Overview', 
                fontsize=16, fontweight='bold', ha='center')
        
        # Field Level (Bottom)
        field_y = 1
        self._draw_sensor_cluster(ax, 1, field_y, 'Soil Sensors')
        self._draw_sensor_cluster(ax, 3, field_y, 'Weather Sensors')
        self._draw_sensor_cluster(ax, 5, field_y, 'Cameras')
        
        # Edge Computing (Middle)
        edge_box = self._create_fancy_box(ax, 1.5, 3, 7, 1, self.colors['processing'])
        ax.text(5, 3.5, 'Edge Computing Unit\n- Data Aggregation\n- Local Processing\n- Real-time Alerts', 
                ha='center', va='center', fontsize=10, fontweight='bold')
        
        # Cloud Level (Top)
        cloud_box = self._create_fancy_box(ax, 2, 5.5, 6, 1, self.colors['ai'])
        ax.text(5, 6, 'Cloud AI Processing\n- Global Models\n- Crop Yield Prediction\n- Pattern Analysis', 
                ha='center', va='center', fontsize=10, fontweight='bold')
        
        # Output (Right)
        output_box = self._create_fancy_box(ax, 8.5, 4, 1.2, 3, self.colors['output'])
        ax.text(9.1, 5.5, 'Dashboard\n&\nMobile App', ha='center', va='center', 
                fontsize=9, fontweight='bold')
        
        # Arrows showing data flow
        self._add_arrow(ax, 2, 2, 2.5, 3)  # Sensors to Edge
        self._add_arrow(ax, 5, 4, 5, 5.5)  # Edge to Cloud
        self._add_arrow(ax, 8.5, 5, 8.5, 5.5)  # Cloud to Output
        
        # External data sources
        ax.text(1, 0.2, 'External APIs\n(Weather, Satellite)', ha='center', va='center', 
                fontsize=8, bbox=dict(boxstyle="round,pad=0.3", facecolor='lightgray'))
        
        plt.tight_layout()
        plt.savefig('system_overview_diagram.png', 
                   dpi=300, bbox_inches='tight')
        plt.close()
        
    def create_ai_pipeline_diagram(self):
        """Create detailed AI processing pipeline diagram"""
        fig, ax = plt.subplots(1, 1, figsize=(14, 10))
        ax.set_xlim(0, 12)
        ax.set_ylim(0, 10)
        ax.axis('off')
        
        # Title
        ax.text(6, 9.5, 'AI Processing Pipeline - Crop Yield Prediction', 
                fontsize=16, fontweight='bold', ha='center')
        
        # Input Layer
        inputs = [
            ('Sensor\nData', 1, 7),
            ('Weather\nData', 1, 5.5),
            ('Historical\nData', 1, 4),
            ('Management\nData', 1, 2.5)
        ]
        
        for label, x, y in inputs:
            box = self._create_fancy_box(ax, x-0.4, y-0.4, 0.8, 0.8, self.colors['sensor'])
            ax.text(x, y, label, ha='center', va='center', fontsize=9, fontweight='bold')
        
        # Preprocessing Layer
        preprocess_boxes = [
            ('Data\nCleaning', 3, 7),
            ('Feature\nEngineering', 3, 5.5),
            ('Data\nFusion', 3, 4),
            ('Validation', 3, 2.5)
        ]
        
        for label, x, y in preprocess_boxes:
            box = self._create_fancy_box(ax, x-0.6, y-0.4, 1.2, 0.8, self.colors['processing'])
            ax.text(x, y, label, ha='center', va='center', fontsize=9, fontweight='bold')
        
        # AI Models Layer
        models = [
            ('Ensemble\nModels', 5.5, 7),
            ('Temporal\nLSTM', 5.5, 5.5),
            ('Crop-specific\nModels', 5.5, 4),
            ('Meta-learner', 5.5, 2.5)
        ]
        
        for label, x, y in models:
            box = self._create_fancy_box(ax, x-0.6, y-0.4, 1.2, 0.8, self.colors['ai'])
            ax.text(x, y, label, ha='center', va='center', fontsize=9, fontweight='bold')
        
        # Output Layer
        outputs = [
            ('Yield\nPrediction', 8, 6.5),
            ('Confidence\nInterval', 8, 5),
            ('Optimization\nRecommendations', 8, 3.5),
            ('Alert\nSystem', 8, 2)
        ]
        
        for label, x, y in outputs:
            box = self._create_fancy_box(ax, x-0.6, y-0.4, 1.2, 0.8, self.colors['output'])
            ax.text(x, y, label, ha='center', va='center', fontsize=9, fontweight='bold')
        
        # Final Dashboard
        dashboard_box = self._create_fancy_box(ax, 10.5, 4.5, 1.2, 2, '#FFE0B2')
        ax.text(11.1, 5.5, 'Dashboard\n&\nNotifications', ha='center', va='center', 
                fontsize=9, fontweight='bold')
        
        # Add arrows between layers
        arrows = [
            # Input to Preprocessing
            (1.4, 7, 2.4, 7),
            (1.4, 5.5, 2.4, 5.5),
            (1.4, 4, 2.4, 4),
            (1.4, 2.5, 2.4, 2.5),
            # Preprocessing to AI
            (3.6, 7, 4.9, 7),
            (3.6, 5.5, 4.9, 5.5),
            (3.6, 4, 4.9, 4),
            (3.6, 2.5, 4.9, 2.5),
            # AI to Output
            (6.1, 7, 7.4, 6.5),
            (6.1, 5.5, 7.4, 5),
            (6.1, 4, 7.4, 3.5),
            (6.1, 2.5, 7.4, 2),
            # Output to Dashboard
            (8.6, 6.5, 10.3, 6),
            (8.6, 5, 10.3, 5.5),
            (8.6, 3.5, 10.3, 5),
            (8.6, 2, 10.3, 4.5)
        ]
        
        for x1, y1, x2, y2 in arrows:
            self._add_arrow(ax, x1, y1, x2, y2)
        
        plt.tight_layout()
        plt.savefig('ai_pipeline_diagram.png', 
                   dpi=300, bbox_inches='tight')
        plt.close()
        
    def create_sensor_network_diagram(self):
        """Create sensor network deployment diagram"""
        fig, ax = plt.subplots(1, 1, figsize=(14, 10))
        ax.set_xlim(0, 14)
        ax.set_ylim(0, 10)
        ax.axis('off')
        
        # Title
        ax.text(7, 9.5, 'Sensor Network Deployment Layout', 
                fontsize=16, fontweight='bold', ha='center')
        
        # Field representation
        field_rect = patches.Rectangle((1, 2), 8, 6, linewidth=2, edgecolor='green', 
                                     facecolor='lightgreen', alpha=0.3)
        ax.add_patch(field_rect)
        ax.text(5, 1.5, 'Agricultural Field (1 hectare example)', 
                fontsize=12, ha='center', fontweight='bold')
        
        # Sensor positions (representing a 1-hectare field)
        sensors = {
            'Soil Moisture': [(2, 7), (4, 7), (6, 7), (8, 7)],
            'Soil Temperature': [(3, 5), (7, 5)],
            'pH Sensors': [(2, 4), (8, 4)],
            'Weather Station': [(5, 8)],
            'PAR Sensors': [(3, 6), (7, 6)],
            'Cameras': [(2, 8), (8, 8)],
            'NPK Sensors': [(5, 3)]
        }
        
        colors_map = {
            'Soil Moisture': 'blue',
            'Soil Temperature': 'red', 
            'pH Sensors': 'purple',
            'Weather Station': 'orange',
            'PAR Sensors': 'yellow',
            'Cameras': 'cyan',
            'NPK Sensors': 'brown'
        }
        
        # Draw sensors
        for sensor_type, positions in sensors.items():
            for x, y in positions:
                circle = patches.Circle((x, y), 0.15, facecolor=colors_map[sensor_type], 
                                      edgecolor='black', alpha=0.8)
                ax.add_patch(circle)
                ax.text(x, y-0.4, sensor_type, ha='center', va='top', fontsize=8)
        
        # Gateway
        gateway = self._create_fancy_box(ax, 10.5, 5, 1, 0.8, 'lightgray')
        ax.text(11, 5.4, 'IoT Gateway', ha='center', va='center', fontsize=10, fontweight='bold')
        
        # Edge Computing Unit
        edge_box = self._create_fancy_box(ax, 10.5, 3.5, 1, 0.8, self.colors['processing'])
        ax.text(11, 3.9, 'Edge Unit', ha='center', va='center', fontsize=10, fontweight='bold')
        
        # Connectivity lines
        for sensor_type, positions in sensors.items():
            for x, y in positions:
                self._add_dashed_line(ax, x, y, 10.5, 5.4, 'gray', alpha=0.5)
        
        # Legend
        legend_y = 2
        ax.text(11, legend_y+1, 'Legend:', fontsize=12, fontweight='bold')
        
        for i, (sensor_type, color) in enumerate(colors_map.items()):
            y_pos = legend_y - i*0.3
            circle = patches.Circle((10.5, y_pos), 0.08, facecolor=color, edgecolor='black')
            ax.add_patch(circle)
            ax.text(11, y_pos, sensor_type, ha='left', va='center', fontsize=8)
        
        plt.tight_layout()
        plt.savefig('sensor_network_diagram.png', 
                   dpi=300, bbox_inches='tight')
        plt.close()
        
    def _create_fancy_box(self, ax, x, y, width, height, color):
        """Create a fancy box with rounded corners"""
        box = FancyBboxPatch((x, y), width, height, boxstyle="round,pad=0.1",
                           facecolor=color, edgecolor='black', linewidth=1)
        ax.add_patch(box)
        return box
        
    def _draw_sensor_cluster(self, ax, x, y, label):
        """Draw a cluster of sensors"""
        # Main sensor box
        main_box = self._create_fancy_box(ax, x-0.5, y-0.3, 1, 0.6, self.colors['sensor'])
        ax.text(x, y, label, ha='center', va='center', fontsize=10, fontweight='bold')
        
        # Small sensor indicators
        for i in range(3):
            sensor_circle = patches.Circle((x-0.3+i*0.3, y-0.7), 0.05, 
                                         facecolor='darkblue', alpha=0.7)
            ax.add_patch(sensor_circle)
    
    def _add_arrow(self, ax, x1, y1, x2, y2, color='black', style='->'):
        """Add arrow between two points"""
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                   arrowprops=dict(arrowstyle=style, color=color, lw=2))
    
    def _add_dashed_line(self, ax, x1, y1, x2, y2, color='gray', style='--', alpha=0.5):
        """Add dashed line between two points"""
        ax.plot([x1, x2], [y1, y2], linestyle=style, color=color, alpha=alpha, linewidth=1)
        
    def generate_all_diagrams(self):
        """Generate all data flow diagrams"""
        print("Generating Smart Agriculture IoT Data Flow Diagrams...")
        
        print("1. Creating system overview diagram...")
        self.create_system_overview()
        
        print("2. Creating AI pipeline diagram...")
        self.create_ai_pipeline_diagram()
        
        print("3. Creating sensor network diagram...")
        self.create_sensor_network_diagram()
        
        print("\\nAll diagrams generated successfully!")
        print("Files created:")
        print("- system_overview_diagram.png")
        print("- ai_pipeline_diagram.png") 
        print("- sensor_network_diagram.png")

def main():
    """Main execution function"""
    generator = DataFlowDiagramGenerator()
    generator.generate_all_diagrams()

if __name__ == "__main__":
    main()