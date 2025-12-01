#!/usr/bin/env python3
"""
Test du plugin M1 dans Docker
Valide que tout fonctionne correctement en mode headless
"""

import sys
import os
import logging

logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')

# Configuration
PLUGIN_PATH = os.environ.get("PLUGIN_PATH", "/opt/plugins/M1_percisio")
PLUGIN_NAME = "M1"

print("\n" + "="*70)
print("🐳 TEST PLUGIN M1 DANS DOCKER")
print("="*70)

# ============ STEP 1 : IMPORT SLICER ============
print("\n[1️⃣  IMPORT SLICER]")
try:
    import slicer
    print("    ✓ Slicer chargé")
    print(f"      Version: {slicer.__version__ if hasattr(slicer, '__version__') else 'N/A'}")
except Exception as e:
    print(f"    ✗ Erreur: {e}")
    sys.exit(1)

# ============ STEP 2 : IMPORT PLUGIN ============
print("\n[2️⃣  IMPORT PLUGIN M1]")
try:
    sys.path.insert(0, PLUGIN_PATH)
    plugin_module = __import__(PLUGIN_NAME)
    print(f"    ✓ Plugin {PLUGIN_NAME} importé")
    print(f"      Fichier: {getattr(plugin_module, '__file__', 'N/A')}")
except Exception as e:
    print(f"    ✗ Erreur d'import: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============ STEP 3 : VÉRIFIER LES CLASSES ============
print("\n[3️⃣  VÉRIFICATION DES CLASSES]")
classes = ["M1", "M1Logic", "M1Widget", "M1ParameterNode", "M1Test"]
classes_ok = True

for class_name in classes:
    if hasattr(plugin_module, class_name):
        print(f"    ✓ {class_name}")
    else:
        print(f"    ✗ {class_name}: MANQUANTE")
        classes_ok = False

if not classes_ok:
    sys.exit(1)

# ============ STEP 4 : VÉRIFIER LES DÉPENDANCES ============
print("\n[4️⃣  VÉRIFICATION DES DÉPENDANCES]")
dependencies = ["TotalSegmentator", "SurfaceToolbox", "vtk"]

for dep in dependencies:
    try:
        __import__(dep)
        print(f"    ✓ {dep}")
    except ImportError:
        print(f"    ⚠ {dep}: non disponible (optionnel)")

# ============ STEP 5 : INSTANCIER LA LOGIQUE ============
print("\n[5️⃣  INSTANCIATION DE M1LOGIC]")
try:
    M1Logic = getattr(plugin_module, "M1Logic")
    logic = M1Logic()
    print(f"    ✓ M1Logic instanciée")
    
    # Vérifier les méthodes
    methods = [m for m in dir(logic) if not m.startswith('_') and callable(getattr(logic, m))]
    print(f"      Méthodes: {len(methods)} trouvées")
    if methods:
        print(f"      Exemples: {', '.join(methods[:5])}")
except Exception as e:
    print(f"    ✗ Erreur: {e}")
    sys.exit(1)

# ============ STEP 6 : VÉRIFIER LES ATTRIBUTS ============
print("\n[6️⃣  ATTRIBUTS DU MODULE]")
public_attrs = [a for a in dir(plugin_module) if not a.startswith('_')]
print(f"    ✓ Total: {len(public_attrs)} attributs")
if public_attrs:
    print(f"      Exemples: {', '.join(public_attrs[:8])}")

# ============ RÉSULTAT FINAL ============
print("\n" + "="*70)
print("✅ TEST RÉUSSI - Plugin M1 opérationnel en Docker !")
print("="*70 + "\n")

# Quitter proprement
slicer.app.quit()
sys.exit(0)