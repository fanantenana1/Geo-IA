# =============================================================================
#  charger_couches_qgis.py
#  Script à exécuter dans la Console Python de QGIS
#  Menu QGIS : Extensions > Console Python > puis coller ce script
# =============================================================================

from qgis.core import (
    QgsProject,
    QgsRasterLayer,
    QgsVectorLayer,
    QgsCoordinateReferenceSystem,
    QgsRectangle,
)
from qgis.utils import iface
import os

# ── CONFIGURATION ─────────────────────────────────────────────────────────────
# Modifiez ces chemins selon l'emplacement de vos fichiers téléchargés

CITY = "Fianarantsoa"   # Nom de la ville (doit correspondre au nom des fichiers)

# Chemin vers vos fichiers (modifier selon votre système)
# Exemple Windows : r"C:\Users\VotreNom\Downloads"
# Exemple Linux/Mac : "/home/votrenom/Downloads"
DOSSIER = r"C:\Users\VotreNom\Downloads"   # ← MODIFIER ICI

TIF_PATH     = os.path.join(DOSSIER, f"{CITY}_stadium.tif")
GEOJSON_PATH = os.path.join(DOSSIER, f"{CITY}_stadium.geojson")

# Coordonnées du centre de la ville (lat, lon) — utilisées pour centrer la vue
VILLES = {
    "Antananarivo": (-18.91368, 47.53613),
    "Antsiranana":  (-12.2787,  49.2917),
    "Fianarantsoa": (-21.4527,  47.0857),
    "Mahajanga":    (-15.7167,  46.3167),
    "Toamasina":    (-18.1492,  49.4023),
    "Toliara":      (-23.3500,  43.6667),
    "Paris":        (48.8566,    2.3522),
}

# ── VÉRIFICATION DES FICHIERS ─────────────────────────────────────────────────
erreurs = []
if not os.path.exists(TIF_PATH):
    erreurs.append(f"❌ Fichier TIF introuvable : {TIF_PATH}")
if not os.path.exists(GEOJSON_PATH):
    erreurs.append(f"❌ Fichier GeoJSON introuvable : {GEOJSON_PATH}")

if erreurs:
    for e in erreurs:
        print(e)
    raise FileNotFoundError("Corrigez les chemins dans la section CONFIGURATION.")

# ── CHARGEMENT DU RASTER (.tif) ───────────────────────────────────────────────
print(f"🔄 Chargement du raster : {TIF_PATH}")
raster_layer = QgsRasterLayer(TIF_PATH, f"{CITY} — Segmentation (TIF)")

if not raster_layer.isValid():
    raise Exception(f"❌ Impossible de charger le raster : {TIF_PATH}")

QgsProject.instance().addMapLayer(raster_layer)
print(f"✅ Raster ajouté : {raster_layer.name()}")

# ── CHARGEMENT DU VECTEUR (.geojson) ─────────────────────────────────────────
print(f"🔄 Chargement du vecteur : {GEOJSON_PATH}")
vector_layer = QgsVectorLayer(GEOJSON_PATH, f"{CITY} — Vecteur (GeoJSON)", "ogr")

if not vector_layer.isValid():
    raise Exception(f"❌ Impossible de charger le vecteur : {GEOJSON_PATH}")

# Style du vecteur : contour violet, remplissage rose semi-transparent
symbol = vector_layer.renderer().symbol()
symbol.setColor(__import__('qgis.PyQt.QtGui', fromlist=['QColor']).QColor(238, 66, 102, 120))
symbol.symbolLayer(0).setStrokeColor(__import__('qgis.PyQt.QtGui', fromlist=['QColor']).QColor(42, 30, 92))
symbol.symbolLayer(0).setStrokeWidth(0.6)

QgsProject.instance().addMapLayer(vector_layer)
print(f"✅ Vecteur ajouté : {vector_layer.name()}")

# ── POSITIONNEMENT DE LA CARTE ────────────────────────────────────────────────
if CITY in VILLES:
    lat, lon = VILLES[CITY]

    # Système de référence WGS84
    crs_wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
    QgsProject.instance().setCrs(crs_wgs84)

    # Zoom sur l'emprise du raster (plus précis que le centre ville)
    canvas = iface.mapCanvas()
    canvas.setExtent(raster_layer.extent())
    canvas.refresh()
    print(f"🗺️  Carte centrée sur {CITY} ({lat}, {lon})")
else:
    # Zoom sur l'emprise du raster si la ville n'est pas dans le dictionnaire
    iface.zoomToActiveLayer()
    print(f"🗺️  Zoom sur l'emprise du raster.")

# ── RÉSUMÉ ────────────────────────────────────────────────────────────────────
print("\n══════════════════════════════════════════════")
print(f"  ✅ Chargement terminé pour : {CITY}")
print(f"  • Raster  : {os.path.basename(TIF_PATH)}")
print(f"  • Vecteur : {os.path.basename(GEOJSON_PATH)}")
print(f"  • SCR     : EPSG:4326 (WGS 84)")
print("══════════════════════════════════════════════")
