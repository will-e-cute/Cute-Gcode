# Créons le module pour parser le G-code
gcode_parser_code = '''
import re
import numpy as np
from typing import List, Dict, Tuple, Optional

class GCodeParser:
    """Parser pour analyser les fichiers G-code et extraire les mouvements 3D"""
    
    def __init__(self):
        self.positions = []
        self.extrusions = []
        self.temperatures = []
        self.speeds = []
        self.comments = []
        self.current_position = [0.0, 0.0, 0.0, 0.0]  # X, Y, Z, E
        self.current_speed = 0.0
        self.current_temp = 0.0
        self.layers = []
        
    def parse_file(self, file_path: str) -> Dict:
        """Parse un fichier G-code complet"""
        self.reset()
        
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        current_layer = 0
        layer_positions = []
        
        for line_num, line in enumerate(lines):
            line = line.strip()
            if not line or line.startswith(';'):
                # Traitement des commentaires pour détecter les couches
                if line.startswith(';LAYER:') or line.startswith('; layer '):
                    if layer_positions:
                        self.layers.append({
                            'layer': current_layer,
                            'positions': layer_positions.copy()
                        })
                        layer_positions.clear()
                    current_layer += 1
                self.comments.append(line)
                continue
            
            # Parse la ligne G-code
            parsed_line = self.parse_line(line)
            if parsed_line:
                self.positions.append(self.current_position.copy())
                layer_positions.append(self.current_position.copy())
        
        # Ajouter la dernière couche
        if layer_positions:
            self.layers.append({
                'layer': current_layer,
                'positions': layer_positions
            })
        
        return {
            'positions': np.array(self.positions),
            'layers': self.layers,
            'comments': self.comments,
            'total_layers': len(self.layers)
        }
    
    def parse_line(self, line: str) -> Optional[Dict]:
        """Parse une ligne G-code individuelle"""
        # Enlever les commentaires
        if ';' in line:
            line = line.split(';')[0].strip()
        
        if not line:
            return None
        
        # Expressions régulières pour extraire les coordonnées
        patterns = {
            'X': r'X([+-]?\\d*\\.?\\d+)',
            'Y': r'Y([+-]?\\d*\\.?\\d+)',
            'Z': r'Z([+-]?\\d*\\.?\\d+)',
            'E': r'E([+-]?\\d*\\.?\\d+)',
            'F': r'F([+-]?\\d*\\.?\\d+)',
        }
        
        result = {}
        
        # Vérifier si c'est un mouvement (G0, G1)
        if 'G0' in line or 'G1' in line:
            for axis, pattern in patterns.items():
                match = re.search(pattern, line)
                if match:
                    value = float(match.group(1))
                    result[axis] = value
                    
                    # Mettre à jour la position actuelle
                    if axis == 'X':
                        self.current_position[0] = value
                    elif axis == 'Y':
                        self.current_position[1] = value
                    elif axis == 'Z':
                        self.current_position[2] = value
                    elif axis == 'E':
                        self.current_position[3] = value
                    elif axis == 'F':
                        self.current_speed = value
        
        # Traitement des températures (M104, M109, M140, M190)
        temp_match = re.search(r'M(?:104|109|140|190).*S([+-]?\\d*\\.?\\d+)', line)
        if temp_match:
            self.current_temp = float(temp_match.group(1))
            result['temp'] = self.current_temp
        
        return result if result else None
    
    def reset(self):
        """Remet à zéro le parser"""
        self.positions.clear()
        self.extrusions.clear()
        self.temperatures.clear()
        self.speeds.clear()
        self.comments.clear()
        self.layers.clear()
        self.current_position = [0.0, 0.0, 0.0, 0.0]
        self.current_speed = 0.0
        self.current_temp = 0.0
    
    def get_print_bounds(self) -> Dict[str, Tuple[float, float]]:
        """Calcule les limites de l'impression"""
        if not self.positions:
            return {}
        
        positions = np.array(self.positions)
        return {
            'X': (positions[:, 0].min(), positions[:, 0].max()),
            'Y': (positions[:, 1].min(), positions[:, 1].max()),
            'Z': (positions[:, 2].min(), positions[:, 2].max()),
        }
    
    def get_total_extrusion(self) -> float:
        """Calcule l'extrusion totale"""
        if not self.positions:
            return 0.0
        
        positions = np.array(self.positions)
        if positions.shape[1] >= 4:
            return positions[:, 3].max()
        return 0.0
'''

# Sauvegarder le parser G-code
with open("gcode_parser.py", "w") as f:
    f.write(gcode_parser_code)

print("Module gcode_parser.py créé avec succès.")
print("Fonctionnalités incluses:")
print("- Parsing des mouvements G0/G1")
print("- Extraction des coordonnées X, Y, Z, E")
print("- Détection des couches")
print("- Extraction des températures")
print("- Calcul des limites d'impression")