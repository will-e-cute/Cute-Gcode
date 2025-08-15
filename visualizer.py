
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
from typing import Dict, List, Optional
import matplotlib.colors as mcolors

class GCodeVisualizer:
    """Visualisateur 3D pour les fichiers G-code"""

    def __init__(self):
        self.fig = None
        self.ax = None
        self.colormap = plt.cm.viridis

    def create_3d_plot(self, positions: np.ndarray, layers: List[Dict] = None, 
                      show_layers: bool = True, show_travel: bool = False) -> None:
        """Crée un graphique 3D des trajectoires d'impression"""

        self.fig = plt.figure(figsize=(12, 9))
        self.ax = self.fig.add_subplot(111, projection='3d')

        if positions.size == 0:
            print("Aucune position à afficher")
            return

        # Extraction des coordonnées
        x = positions[:, 0]
        y = positions[:, 1]
        z = positions[:, 2]

        if show_layers and layers:
            self._plot_by_layers(layers)
        else:
            # Plot simple de toutes les positions
            self.ax.plot(x, y, z, 'b-', linewidth=0.5, alpha=0.7)

            # Points de début et fin
            self.ax.scatter(x[0], y[0], z[0], color='green', s=50, 
                          label='Début', alpha=1.0)
            self.ax.scatter(x[-1], y[-1], z[-1], color='red', s=50, 
                          label='Fin', alpha=1.0)

        self._setup_plot_appearance(x, y, z)

    def _plot_by_layers(self, layers: List[Dict]) -> None:
        """Affiche les couches avec des couleurs différentes"""
        n_layers = len(layers)
        colors = plt.cm.rainbow(np.linspace(0, 1, n_layers))

        for i, layer_data in enumerate(layers):
            positions = np.array(layer_data['positions'])
            if positions.size == 0:
                continue

            x = positions[:, 0]
            y = positions[:, 1]
            z = positions[:, 2]

            color = colors[i]
            alpha = 0.8 if i == len(layers) - 1 else 0.6  # Dernière couche plus visible

            self.ax.plot(x, y, z, color=color, linewidth=1.0, alpha=alpha,
                        label=f'Couche {layer_data["layer"]}' if i < 10 else "")

    def _setup_plot_appearance(self, x: np.ndarray, y: np.ndarray, z: np.ndarray) -> None:
        """Configure l'apparence du graphique 3D"""
        # Titres et labels
        self.ax.set_xlabel('X (mm)', fontsize=10)
        self.ax.set_ylabel('Y (mm)', fontsize=10)
        self.ax.set_zlabel('Z (mm)', fontsize=10)
        self.ax.set_title('Visualisation 3D du G-code', fontsize=12, fontweight='bold')

        # Égaliser les proportions
        max_range = np.array([x.max()-x.min(), y.max()-y.min(), z.max()-z.min()]).max() / 2.0
        mid_x = (x.max()+x.min()) * 0.5
        mid_y = (y.max()+y.min()) * 0.5
        mid_z = (z.max()+z.min()) * 0.5

        self.ax.set_xlim(mid_x - max_range, mid_x + max_range)
        self.ax.set_ylim(mid_y - max_range, mid_y + max_range)
        self.ax.set_zlim(mid_z - max_range, mid_z + max_range)

        # Grille et style
        self.ax.grid(True, alpha=0.3)
        self.ax.legend(loc='upper right', bbox_to_anchor=(1.15, 1))

        # Vue par défaut
        self.ax.view_init(elev=20, azim=45)

    def plot_layer_analysis(self, layers: List[Dict]) -> None:
        """Crée un graphique d'analyse des couches"""
        if not layers:
            print("Aucune couche à analyser")
            return

        # Préparer les données
        layer_numbers = [layer['layer'] for layer in layers]
        layer_heights = []
        points_per_layer = []

        for layer in layers:
            positions = np.array(layer['positions'])
            if positions.size > 0:
                layer_heights.append(positions[:, 2].mean())
                points_per_layer.append(len(positions))
            else:
                layer_heights.append(0)
                points_per_layer.append(0)

        # Créer le graphique d'analyse
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))

        # Graphique 1: Hauteur par couche
        ax1.plot(layer_numbers, layer_heights, 'b-o', linewidth=2, markersize=4)
        ax1.set_xlabel('Numéro de couche')
        ax1.set_ylabel('Hauteur moyenne (mm)')
        ax1.set_title('Hauteur par couche')
        ax1.grid(True, alpha=0.3)

        # Graphique 2: Complexité par couche (nombre de points)
        ax2.bar(layer_numbers, points_per_layer, alpha=0.7, color='orange')
        ax2.set_xlabel('Numéro de couche')
        ax2.set_ylabel('Nombre de mouvements')
        ax2.set_title('Complexité par couche')
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.show()

    def create_heatmap(self, positions: np.ndarray) -> None:
        """Crée une carte de chaleur des mouvements"""
        if positions.size == 0:
            return

        x = positions[:, 0]
        y = positions[:, 1]

        # Créer un histogramme 2D
        fig, ax = plt.subplots(figsize=(10, 8))

        # Histogramme 2D avec densité
        hist, xedges, yedges = np.histogram2d(x, y, bins=50)

        # Affichage
        im = ax.imshow(hist.T, origin='lower', 
                      extent=[xedges[0], xedges[-1], yedges[0], yedges[-1]], 
                      cmap='hot', interpolation='bilinear')

        ax.set_xlabel('X (mm)')
        ax.set_ylabel('Y (mm)')
        ax.set_title('Carte de densité des mouvements')

        # Barre de couleur
        cbar = plt.colorbar(im)
        cbar.set_label('Densité de mouvements')

        plt.show()

    def show_plot(self) -> None:
        """Affiche le graphique"""
        if self.fig:
            plt.tight_layout()
            plt.show()
        else:
            print("Aucun graphique à afficher. Utilisez create_3d_plot() d'abord.")

    def save_plot(self, filename: str) -> None:
        """Sauvegarde le graphique"""
        if self.fig:
            self.fig.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Graphique sauvegardé: {filename}")
        else:
            print("Aucun graphique à sauvegarder.")

    def animate_layers(self, layers: List[Dict], interval: int = 200) -> None:
        """Animation des couches (version simple)"""
        from matplotlib.animation import FuncAnimation

        if not layers:
            return

        self.fig = plt.figure(figsize=(10, 8))
        self.ax = self.fig.add_subplot(111, projection='3d')

        # Calculer les limites globales
        all_positions = []
        for layer in layers:
            all_positions.extend(layer['positions'])

        if not all_positions:
            return

        all_pos = np.array(all_positions)
        x_range = [all_pos[:, 0].min(), all_pos[:, 0].max()]
        y_range = [all_pos[:, 1].min(), all_pos[:, 1].max()]
        z_range = [all_pos[:, 2].min(), all_pos[:, 2].max()]

        def animate(frame):
            self.ax.clear()

            # Afficher les couches jusqu'au frame actuel
            for i in range(min(frame + 1, len(layers))):
                positions = np.array(layers[i]['positions'])
                if positions.size > 0:
                    x = positions[:, 0]
                    y = positions[:, 1]
                    z = positions[:, 2]

                    alpha = 1.0 if i == frame else 0.3
                    self.ax.plot(x, y, z, alpha=alpha, linewidth=1.5)

            # Configuration
            self.ax.set_xlim(x_range)
            self.ax.set_ylim(y_range)
            self.ax.set_zlim(z_range)
            self.ax.set_xlabel('X (mm)')
            self.ax.set_ylabel('Y (mm)')
            self.ax.set_zlabel('Z (mm)')
            self.ax.set_title(f'Animation - Couche {frame + 1}/{len(layers)}')

        anim = FuncAnimation(self.fig, animate, frames=len(layers), 
                           interval=interval, repeat=True)

        plt.show()
        return anim
