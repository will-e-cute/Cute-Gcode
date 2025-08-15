#!/usr/bin/env python3
"""
G-Code Analyzer - Analyseur et visualisateur de fichiers G-code
Auteur: Assistant IA
Version: 1.0 - Interface CustomTkinter

Ce programme analyse les fichiers G-code d'impression 3D et génère:
- Une visualisation 3D du modèle
- Un rapport détaillé des paramètres d'impression
- Des graphiques d'analyse des couches
"""

import os
import sys
import argparse
import customtkinter as ctk
from tkinter import filedialog, messagebox
import matplotlib.pyplot as plt
from gcode_parser import GCodeParser
from visualizer import GCodeVisualizer
from parameter_extractor import ParameterExtractor

# Configuration de CustomTkinter
ctk.set_appearance_mode("dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class GCodeAnalyzerGUI:
    """Interface graphique moderne pour l'analyseur G-code avec CustomTkinter"""

    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("G-Code Analyzer v1.0 - Modern Interface")
        self.root.geometry("1000x700")

        self.parser = GCodeParser()
        self.visualizer = GCodeVisualizer()
        self.extractor = ParameterExtractor()

        self.current_file = None
        self.parsed_data = None

        self.create_gui()

    def create_gui(self):
        """Crée l'interface utilisateur moderne"""

        # Titre principal
        title_label = ctk.CTkLabel(self.root, text="🔧 G-Code Analyzer", 
                                  font=ctk.CTkFont(size=24, weight="bold"))
        title_label.pack(pady=(20, 10))

        # Frame principal avec padding
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Frame pour les contrôles principaux
        control_frame = ctk.CTkFrame(main_frame)
        control_frame.pack(fill="x", padx=20, pady=20)

        # Section de chargement de fichier
        file_section = ctk.CTkFrame(control_frame)
        file_section.pack(fill="x", pady=(0, 15))

        file_title = ctk.CTkLabel(file_section, text="📁 Fichier G-Code", 
                                 font=ctk.CTkFont(size=16, weight="bold"))
        file_title.pack(pady=10)

        self.load_btn = ctk.CTkButton(file_section, text="Charger un fichier G-code", 
                                     command=self.load_gcode_file, height=40,
                                     font=ctk.CTkFont(size=14, weight="bold"))
        self.load_btn.pack(pady=(0, 10))

        self.file_label = ctk.CTkLabel(file_section, text="Aucun fichier chargé", 
                                      text_color="gray")
        self.file_label.pack(pady=(0, 10))

        # Section des actions
        action_section = ctk.CTkFrame(control_frame)
        action_section.pack(fill="x", pady=(0, 15))

        action_title = ctk.CTkLabel(action_section, text="⚡ Actions", 
                                   font=ctk.CTkFont(size=16, weight="bold"))
        action_title.pack(pady=(10, 15))

        # Frame pour les boutons d'action
        button_frame = ctk.CTkFrame(action_section)
        button_frame.pack(fill="x", padx=20, pady=(0, 15))

        # Grille de boutons
        self.viz_btn = ctk.CTkButton(button_frame, text="📊 Visualisation 3D", 
                                    command=self.show_3d_visualization, height=40,
                                    state="disabled", font=ctk.CTkFont(size=12, weight="bold"))
        self.viz_btn.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        self.layers_btn = ctk.CTkButton(button_frame, text="📈 Analyse Couches", 
                                       command=self.show_layer_analysis, height=40,
                                       state="disabled", font=ctk.CTkFont(size=12, weight="bold"))
        self.layers_btn.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        self.anim_btn = ctk.CTkButton(button_frame, text="🎬 Animation", 
                                     command=self.show_animation, height=40,
                                     state="disabled", font=ctk.CTkFont(size=12, weight="bold"))
        self.anim_btn.grid(row=0, column=2, padx=10, pady=10, sticky="ew")

        self.heatmap_btn = ctk.CTkButton(button_frame, text="🔥 Carte Chaleur", 
                                        command=self.show_heatmap, height=40,
                                        state="disabled", font=ctk.CTkFont(size=12, weight="bold"))
        self.heatmap_btn.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

        self.export_btn = ctk.CTkButton(button_frame, text="💾 Exporter CSV", 
                                       command=self.export_csv, height=40,
                                       state="disabled", font=ctk.CTkFont(size=12, weight="bold"))
        self.export_btn.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        self.save_plot_btn = ctk.CTkButton(button_frame, text="📸 Sauver Image", 
                                          command=self.save_plot, height=40,
                                          state="disabled", font=ctk.CTkFont(size=12, weight="bold"))
        self.save_plot_btn.grid(row=1, column=2, padx=10, pady=10, sticky="ew")

        # Configuration du grid
        button_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Zone de texte pour les résultats
        result_section = ctk.CTkFrame(main_frame)
        result_section.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        result_title = ctk.CTkLabel(result_section, text="📋 Rapport d'Analyse", 
                                   font=ctk.CTkFont(size=16, weight="bold"))
        result_title.pack(pady=(15, 10))

        self.text_area = ctk.CTkTextbox(result_section, font=ctk.CTkFont(family="Courier", size=11))
        self.text_area.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Frame de statut
        status_frame = ctk.CTkFrame(self.root)
        status_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.status_label = ctk.CTkLabel(status_frame, text="🔵 Prêt - Chargez un fichier G-code pour commencer", 
                                        font=ctk.CTkFont(size=12))
        self.status_label.pack(pady=10)

        # Menu pour les paramètres
        self.create_settings_menu()

    def create_settings_menu(self):
        """Crée le menu des paramètres"""
        settings_frame = ctk.CTkFrame(self.root)
        settings_frame.pack(fill="x", padx=20, pady=(0, 10))

        # Switch pour le mode sombre/clair
        self.appearance_switch = ctk.CTkSwitch(settings_frame, text="Mode Sombre", 
                                              command=self.change_appearance_mode)
        self.appearance_switch.pack(side="left", padx=20, pady=10)
        self.appearance_switch.select()  # Mode sombre par défaut

        # Bouton à propos
        about_btn = ctk.CTkButton(settings_frame, text="ℹ️ À Propos", 
                                 command=self.show_about, width=100)
        about_btn.pack(side="right", padx=20, pady=10)

    def change_appearance_mode(self):
        """Change le mode d'apparence"""
        if self.appearance_switch.get():
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")

    def show_about(self):
        """Affiche la fenêtre À propos"""
        about_window = ctk.CTkToplevel(self.root)
        about_window.title("À Propos")
        about_window.geometry("400x300")
        about_window.resizable(False, False)

        # Contenu de la fenêtre
        about_text = """
🔧 G-Code Analyzer v1.0

Un outil moderne d'analyse de fichiers G-code 
pour l'impression 3D.

Fonctionnalités:
• Visualisation 3D interactive
• Analyse détaillée des couches
• Animation du processus d'impression
• Extraction des paramètres d'impression
• Export de données en CSV
• Interface moderne avec CustomTkinter

Développé avec Python et amour ❤️
        """

        about_label = ctk.CTkLabel(about_window, text=about_text, 
                                  font=ctk.CTkFont(size=12), justify="left")
        about_label.pack(expand=True, fill="both", padx=20, pady=20)

        close_btn = ctk.CTkButton(about_window, text="Fermer", 
                                 command=about_window.destroy)
        close_btn.pack(pady=(0, 20))

    def load_gcode_file(self):
        """Charge et analyse un fichier G-code"""
        file_path = filedialog.askopenfilename(
            title="Sélectionner un fichier G-code",
            filetypes=[("G-code files", "*.gcode"), ("G-code files", "*.g"), 
                      ("Tous les fichiers", "*.*")]
        )

        if not file_path:
            return

        try:
            self.status_label.configure(text="🔄 Chargement et analyse du fichier...")
            self.root.update()

            # Parser le fichier
            self.parsed_data = self.parser.parse_file(file_path)

            # Extraire les paramètres
            parameters = self.extractor.extract_all_parameters(
                file_path, self.parsed_data['positions']
            )

            # Mettre à jour l'interface
            self.current_file = file_path
            filename = os.path.basename(file_path)
            self.file_label.configure(text=f"📄 {filename}", text_color="white")

            # Activer les boutons
            buttons = [self.viz_btn, self.layers_btn, self.anim_btn, 
                      self.heatmap_btn, self.export_btn, self.save_plot_btn]
            for btn in buttons:
                btn.configure(state="normal")

            # Afficher le rapport
            report = self.extractor.format_parameters_report(parameters)
            self.text_area.delete("1.0", "end")
            self.text_area.insert("1.0", report)

            # Statistiques dans la barre de statut
            n_positions = len(self.parsed_data['positions'])
            n_layers = len(self.parsed_data['layers'])
            self.status_label.configure(text=f"✅ Chargé: {n_positions} mouvements, {n_layers} couches")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement:\n{str(e)}")
            self.status_label.configure(text="❌ Erreur de chargement")

    def show_3d_visualization(self):
        """Affiche la visualisation 3D"""
        if not self.parsed_data:
            return

        try:
            self.status_label.configure(text="🎨 Génération de la visualisation 3D...")
            self.root.update()

            positions = self.parsed_data['positions']
            layers = self.parsed_data['layers']

            self.visualizer.create_3d_plot(positions, layers, show_layers=True)
            self.visualizer.show_plot()

            self.status_label.configure(text="✅ Visualisation 3D affichée")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la visualisation:\n{str(e)}")
            self.status_label.configure(text="❌ Erreur de visualisation")

    def show_layer_analysis(self):
        """Affiche l'analyse des couches"""
        if not self.parsed_data:
            return

        try:
            self.status_label.configure(text="📊 Génération de l'analyse des couches...")
            self.root.update()

            layers = self.parsed_data['layers']
            self.visualizer.plot_layer_analysis(layers)

            self.status_label.configure(text="✅ Analyse des couches affichée")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'analyse:\n{str(e)}")
            self.status_label.configure(text="❌ Erreur d'analyse")

    def show_animation(self):
        """Affiche l'animation des couches"""
        if not self.parsed_data:
            return

        try:
            layers = self.parsed_data['layers']
            if len(layers) > 50:
                # Créer une fenêtre de confirmation personnalisée
                result = messagebox.askyesno("Animation", 
                    f"Le fichier contient {len(layers)} couches.\n"
                    "L'animation pourrait être lente. Continuer?")
                if not result:
                    return

            self.status_label.configure(text="🎬 Génération de l'animation...")
            self.root.update()

            self.visualizer.animate_layers(layers, interval=100)

            self.status_label.configure(text="✅ Animation générée")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'animation:\n{str(e)}")
            self.status_label.configure(text="❌ Erreur d'animation")

    def show_heatmap(self):
        """Affiche la carte de chaleur"""
        if not self.parsed_data:
            return

        try:
            self.status_label.configure(text="🔥 Génération de la carte de chaleur...")
            self.root.update()

            positions = self.parsed_data['positions']
            self.visualizer.create_heatmap(positions)

            self.status_label.configure(text="✅ Carte de chaleur affichée")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la génération:\n{str(e)}")
            self.status_label.configure(text="❌ Erreur de génération")

    def export_csv(self):
        """Exporte les paramètres en CSV"""
        if not self.parsed_data:
            return

        try:
            # Demander où sauvegarder
            file_path = filedialog.asksaveasfilename(
                title="Sauvegarder les paramètres",
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("Tous les fichiers", "*.*")]
            )

            if file_path:
                parameters = self.extractor.extract_all_parameters(
                    self.current_file, self.parsed_data['positions']
                )
                self.extractor.export_parameters_csv(parameters, file_path)
                self.status_label.configure(text=f"✅ Exporté vers: {os.path.basename(file_path)}")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export:\n{str(e)}")
            self.status_label.configure(text="❌ Erreur d'export")

    def save_plot(self):
        """Sauvegarde le graphique actuel"""
        try:
            file_path = filedialog.asksaveasfilename(
                title="Sauvegarder le graphique",
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("PDF files", "*.pdf"), 
                          ("SVG files", "*.svg"), ("Tous les fichiers", "*.*")]
            )

            if file_path:
                self.visualizer.save_plot(file_path)
                self.status_label.configure(text=f"✅ Image sauvegardée: {os.path.basename(file_path)}")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde:\n{str(e)}")
            self.status_label.configure(text="❌ Erreur de sauvegarde")

    def run(self):
        """Lance l'interface graphique"""
        self.root.mainloop()

def main():
    """Fonction principale"""
    parser = argparse.ArgumentParser(
        description="Analyseur et visualisateur de fichiers G-code pour impression 3D"
    )

    parser.add_argument("--file", "-f", help="Fichier G-code à analyser")
    parser.add_argument("--gui", "-g", action="store_true", 
                       help="Lancer l'interface graphique")
    parser.add_argument("--visualize", "-v", action="store_true", 
                       help="Afficher la visualisation 3D")
    parser.add_argument("--report", "-r", action="store_true", 
                       help="Générer un rapport des paramètres")
    parser.add_argument("--export-csv", help="Exporter les paramètres en CSV")

    args = parser.parse_args()

    # Mode interface graphique
    if args.gui or not args.file:
        app = GCodeAnalyzerGUI()
        app.run()
        return

    # Mode ligne de commande
    if not os.path.exists(args.file):
        print(f"Erreur: Le fichier {args.file} n'existe pas.")
        sys.exit(1)

    try:
        print(f"Analyse du fichier: {args.file}")

        # Parser le fichier
        gcode_parser = GCodeParser()
        parsed_data = gcode_parser.parse_file(args.file)

        # Extraire les paramètres
        extractor = ParameterExtractor()
        parameters = extractor.extract_all_parameters(args.file, parsed_data['positions'])

        # Générer le rapport
        if args.report:
            report = extractor.format_parameters_report(parameters)
            print(report)

        # Exporter en CSV
        if args.export_csv:
            extractor.export_parameters_csv(parameters, args.export_csv)

        # Visualisation
        if args.visualize:
            visualizer = GCodeVisualizer()
            positions = parsed_data['positions']
            layers = parsed_data['layers']

            visualizer.create_3d_plot(positions, layers, show_layers=True)
            visualizer.show_plot()

        print(f"\nAnalyse terminée:")
        print(f"- {len(parsed_data['positions'])} mouvements analysés")
        print(f"- {len(parsed_data['layers'])} couches détectées")

    except Exception as e:
        print(f"Erreur lors de l'analyse: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
