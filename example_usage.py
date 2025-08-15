#!/usr/bin/env python3
'''
Exemple d'utilisation du G-Code Analyzer en mode programmation
'''

from gcode_parser import GCodeParser
from visualizer import GCodeVisualizer  
from parameter_extractor import ParameterExtractor

def analyze_gcode_file(file_path):
    '''Exemple d'analyse programmatique d'un fichier G-code'''

    # Initialiser les modules
    parser = GCodeParser()
    visualizer = GCodeVisualizer()
    extractor = ParameterExtractor()

    # Parser le fichier
    print(f"Analyse du fichier: {file_path}")
    parsed_data = parser.parse_file(file_path)

    # Extraire les paramètres
    parameters = extractor.extract_all_parameters(file_path, parsed_data['positions'])

    # Afficher le rapport
    report = extractor.format_parameters_report(parameters)
    print(report)

    # Créer la visualisation 3D
    positions = parsed_data['positions']
    layers = parsed_data['layers']

    visualizer.create_3d_plot(positions, layers, show_layers=True)
    visualizer.show_plot()

    # Statistiques rapides
    print(f"\nStatistiques rapides:")
    print(f"- Mouvements: {len(positions)}")
    print(f"- Couches: {len(layers)}")

    bounds = parser.get_print_bounds()
    if bounds:
        print(f"- Dimensions X: {bounds['X'][0]:.1f} à {bounds['X'][1]:.1f} mm")
        print(f"- Dimensions Y: {bounds['Y'][0]:.1f} à {bounds['Y'][1]:.1f} mm")
        print(f"- Hauteur Z: {bounds['Z'][0]:.1f} à {bounds['Z'][1]:.1f} mm")

if __name__ == "__main__":
    # Exemple d'utilisation
    file_path = "exemple.gcode"  # Remplacez par votre fichier

    try:
        analyze_gcode_file(file_path)
    except FileNotFoundError:
        print(f"Fichier {file_path} non trouvé.")
        print("Utilisez python main.py pour l'interface graphique.")
    except Exception as e:
        print(f"Erreur: {e}")
