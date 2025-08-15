
import re
from typing import Dict, List, Optional, Any
import numpy as np

class ParameterExtractor:
    """Extracteur de paramètres d'impression depuis un fichier G-code"""

    def __init__(self):
        self.parameters = {}
        self.slicer_settings = {}
        self.print_statistics = {}

    def extract_all_parameters(self, file_path: str, positions: np.ndarray = None) -> Dict[str, Any]:
        """Extrait tous les paramètres disponibles du fichier G-code"""

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')

        # Extraire les paramètres de base
        self._extract_basic_parameters(lines)

        # Extraire les réglages du slicer
        self._extract_slicer_settings(content, lines)

        # Calculer les statistiques d'impression
        if positions is not None:
            self._calculate_print_statistics(lines, positions)

        return {
            'basic_parameters': self.parameters,
            'slicer_settings': self.slicer_settings,
            'print_statistics': self.print_statistics
        }

    def _extract_basic_parameters(self, lines: List[str]) -> None:
        """Extrait les paramètres de base du G-code"""

        self.parameters = {
            'nozzle_temperature': None,
            'bed_temperature': None,
            'layer_height': None,
            'print_speed': None,
            'infill_speed': None,
            'travel_speed': None,
            'filament_diameter': None,
            'nozzle_diameter': None,
            'print_time_estimate': None,
            'filament_used': None,
            'total_layers': 0
        }

        for line in lines:
            line = line.strip()

            # Températures
            if 'M104' in line or 'M109' in line:  # Température extrudeur
                temp_match = re.search(r'S([+-]?\d*\.?\d+)', line)
                if temp_match:
                    self.parameters['nozzle_temperature'] = float(temp_match.group(1))

            if 'M140' in line or 'M190' in line:  # Température plateau
                temp_match = re.search(r'S([+-]?\d*\.?\d+)', line)
                if temp_match:
                    self.parameters['bed_temperature'] = float(temp_match.group(1))

            # Vitesses dans les commentaires du slicer
            if '; Print speed:' in line:
                speed_match = re.search(r'([+-]?\d*\.?\d+)', line.split(':')[1])
                if speed_match:
                    self.parameters['print_speed'] = float(speed_match.group(1))

            if '; Travel speed:' in line:
                speed_match = re.search(r'([+-]?\d*\.?\d+)', line.split(':')[1])
                if speed_match:
                    self.parameters['travel_speed'] = float(speed_match.group(1))

            # Hauteur de couche
            if '; Layer height:' in line:
                height_match = re.search(r'([+-]?\d*\.?\d+)', line.split(':')[1])
                if height_match:
                    self.parameters['layer_height'] = float(height_match.group(1))

            # Diamètres
            if '; Filament diameter:' in line or '; filament_diameter' in line:
                diam_match = re.search(r'([+-]?\d*\.?\d+)', line.split('=')[1] if '=' in line else line.split(':')[1])
                if diam_match:
                    self.parameters['filament_diameter'] = float(diam_match.group(1))

            if '; Nozzle diameter:' in line or '; nozzle_diameter' in line:
                diam_match = re.search(r'([+-]?\d*\.?\d+)', line.split('=')[1] if '=' in line else line.split(':')[1])
                if diam_match:
                    self.parameters['nozzle_diameter'] = float(diam_match.group(1))

            # Temps d'impression estimé
            if '; Estimated printing time:' in line or '; TIME:' in line:
                time_str = line.split(':')[1].strip() if ':' in line else ""
                self.parameters['print_time_estimate'] = time_str

            # Filament utilisé
            if '; Filament used:' in line or '; filament used =' in line:
                filament_match = re.search(r'([+-]?\d*\.?\d+)', line)
                if filament_match:
                    self.parameters['filament_used'] = float(filament_match.group(1))

            # Couches
            if ';LAYER:' in line or '; layer ' in line.lower():
                self.parameters['total_layers'] += 1

    def _extract_slicer_settings(self, content: str, lines: List[str]) -> None:
        """Extrait les réglages spécifiques du slicer"""

        self.slicer_settings = {
            'slicer_name': 'Unknown',
            'slicer_version': None,
            'profile_name': None,
            'infill_percentage': None,
            'infill_pattern': None,
            'supports': None,
            'brim_width': None,
            'skirt_lines': None,
            'retraction_distance': None,
            'retraction_speed': None
        }

        # Détection du slicer
        if 'Cura' in content or 'CURA' in content:
            self.slicer_settings['slicer_name'] = 'Cura'
            self._extract_cura_settings(lines)
        elif 'PrusaSlicer' in content or 'Slic3r' in content:
            self.slicer_settings['slicer_name'] = 'PrusaSlicer/Slic3r'
            self._extract_prusa_settings(lines)
        elif 'Simplify3D' in content:
            self.slicer_settings['slicer_name'] = 'Simplify3D'
            self._extract_s3d_settings(lines)

        # Réglages génériques
        for line in lines:
            line = line.strip()

            # Pourcentage de remplissage
            if '; Fill density:' in line or '; infill_sparse_density' in line:
                infill_match = re.search(r'([+-]?\d*\.?\d+)', line.split('=')[1] if '=' in line else line.split(':')[1])
                if infill_match:
                    self.slicer_settings['infill_percentage'] = float(infill_match.group(1))

            # Type de remplissage
            if '; Fill pattern:' in line or '; infill_pattern' in line:
                pattern = line.split('=')[1].strip() if '=' in line else line.split(':')[1].strip()
                self.slicer_settings['infill_pattern'] = pattern

    def _extract_cura_settings(self, lines: List[str]) -> None:
        """Extrait les réglages spécifiques à Cura"""
        for line in lines:
            if ';Generated with Cura' in line:
                version_match = re.search(r'Cura_SteamEngine ([\d\.]+)', line)
                if version_match:
                    self.slicer_settings['slicer_version'] = version_match.group(1)

    def _extract_prusa_settings(self, lines: List[str]) -> None:
        """Extrait les réglages spécifiques à PrusaSlicer"""
        for line in lines:
            if '; generated by PrusaSlicer' in line:
                version_match = re.search(r'PrusaSlicer ([\d\.]+)', line)
                if version_match:
                    self.slicer_settings['slicer_version'] = version_match.group(1)

    def _extract_s3d_settings(self, lines: List[str]) -> None:
        """Extrait les réglages spécifiques à Simplify3D"""
        for line in lines:
            if 'Simplify3D' in line:
                version_match = re.search(r'Version ([\d\.]+)', line)
                if version_match:
                    self.slicer_settings['slicer_version'] = version_match.group(1)

    def _calculate_print_statistics(self, lines: List[str], positions: np.ndarray) -> None:
        """Calcule les statistiques d'impression"""

        if positions.size == 0:
            return

        # Dimensions de l'objet
        x_min, x_max = positions[:, 0].min(), positions[:, 0].max()
        y_min, y_max = positions[:, 1].min(), positions[:, 1].max()
        z_min, z_max = positions[:, 2].min(), positions[:, 2].max()

        # Distance totale parcourue
        distances = np.sqrt(np.diff(positions[:, 0])**2 + 
                           np.diff(positions[:, 1])**2 + 
                           np.diff(positions[:, 2])**2)
        total_distance = np.sum(distances)

        # Extrusion totale
        total_extrusion = positions[:, 3].max() - positions[:, 3].min() if positions.shape[1] >= 4 else 0

        self.print_statistics = {
            'object_dimensions': {
                'width': round(x_max - x_min, 2),
                'depth': round(y_max - y_min, 2),
                'height': round(z_max - z_min, 2)
            },
            'print_bounds': {
                'x_min': round(x_min, 2), 'x_max': round(x_max, 2),
                'y_min': round(y_min, 2), 'y_max': round(y_max, 2),
                'z_min': round(z_min, 2), 'z_max': round(z_max, 2)
            },
            'total_travel_distance': round(total_distance, 2),
            'total_extrusion_length': round(total_extrusion, 2),
            'number_of_movements': len(positions),
            'average_layer_height': round((z_max - z_min) / max(self.parameters.get('total_layers', 1), 1), 3)
        }

    def format_parameters_report(self, parameters: Dict[str, Any]) -> str:
        """Formate un rapport lisible des paramètres"""

        report = "=== RAPPORT D'ANALYSE G-CODE ===\n\n"

        # Paramètres de base
        basic = parameters.get('basic_parameters', {})
        report += "PARAMÈTRES DE BASE:\n"
        report += "-" * 20 + "\n"

        for key, value in basic.items():
            if value is not None:
                key_name = key.replace('_', ' ').title()
                report += f"{key_name}: {value}\n"

        # Réglages du slicer
        slicer = parameters.get('slicer_settings', {})
        report += "\nRÉGLAGES DU SLICER:\n"
        report += "-" * 20 + "\n"

        for key, value in slicer.items():
            if value is not None:
                key_name = key.replace('_', ' ').title()
                report += f"{key_name}: {value}\n"

        # Statistiques
        stats = parameters.get('print_statistics', {})
        if stats:
            report += "\nSTATISTIQUES D'IMPRESSION:\n"
            report += "-" * 25 + "\n"

            if 'object_dimensions' in stats:
                dims = stats['object_dimensions']
                report += f"Dimensions: {dims['width']} x {dims['depth']} x {dims['height']} mm\n"

            for key, value in stats.items():
                if key != 'object_dimensions' and key != 'print_bounds':
                    key_name = key.replace('_', ' ').title()
                    report += f"{key_name}: {value}\n"

        return report

    def export_parameters_csv(self, parameters: Dict[str, Any], filename: str) -> None:
        """Exporte les paramètres en CSV"""
        import csv

        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Catégorie', 'Paramètre', 'Valeur'])

            for category, params in parameters.items():
                if isinstance(params, dict):
                    for param, value in params.items():
                        writer.writerow([category, param, value])
                else:
                    writer.writerow([category, '', params])

        print(f"Paramètres exportés vers: {filename}")
