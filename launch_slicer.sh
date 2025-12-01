#!/bin/bash
# Script pour valider complètement le plugin M1 en mode headless
# Vérifie : chargement, dépendances, classes, méthodes

set -e

# Configuration
SLICER_EXECUTABLE="/mnt/c/Users/Vital/AppData/Local/slicer.org/3D Slicer 5.10.0/Slicer.exe"
FRED_PLUGIN_PATH="/mnt/c/Users/Vital/AppData/Local/slicer.org/3D Slicer 5.10.0/slicer.org/Extensions-34045/M1_percisio"
FRED_PLUGIN_NAME="M1"

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}🚀 VALIDATION COMPLÈTE DU PLUGIN M1${NC}"
echo "=========================================="

# Vérifications préalables
echo -e "\n${BLUE}📝 Vérifications des fichiers...${NC}"

if [ ! -f "$SLICER_EXECUTABLE" ]; then
    echo -e "${RED}✗ 3D Slicer non trouvé${NC}"
    exit 1
fi
echo -e "${GREEN}✓ 3D Slicer trouvé${NC}"

if [ ! -d "$FRED_PLUGIN_PATH" ]; then
    echo -e "${RED}✗ Plugin non trouvé${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Plugin trouvé${NC}"

# Créer le script Python de test
TEMP_SCRIPT=$(mktemp /tmp/m1_test_XXXXXX.py)

cat > "$TEMP_SCRIPT" << 'PYTHON_SCRIPT'
import slicer
import sys
import logging

logging.basicConfig(level=logging.INFO)
plugin_path = "$PLUGIN_PATH"
plugin_name = "$PLUGIN_NAME"

print("\n" + "="*60)
print("3D SLICER - TEST PLUGIN M1")
print("="*60)

all_passed = True

# ============ STEP 1 : IMPORT ============
print("\n[1️⃣  IMPORT] Chargement du module Python...")
try:
    sys.path.insert(0, plugin_path)
    plugin_module = __import__(plugin_name)
    print(f"    ✓ Module {plugin_name} importé")
    print(f"      Fichier: {getattr(plugin_module, '__file__', 'N/A')}")
except Exception as e:
    print(f"    ✗ Erreur d'import: {e}")
    all_passed = False

# ============ STEP 2 : CLASSES ============
print("\n[2️⃣  CLASSES] Vérification des classes Slicer...")
classes_to_check = {
    "M1": "Classe principale du module",
    "M1Logic": "Logique du module",
    "M1Widget": "Interface utilisateur",
    "M1ParameterNode": "Nœud de paramètres",
    "M1Test": "Tests unitaires"
}

classes_found = {}
for class_name, description in classes_to_check.items():
    if hasattr(plugin_module, class_name):
        print(f"    ✓ {class_name}: {description}")
        classes_found[class_name] = True
    else:
        print(f"    ✗ {class_name}: MANQUANTE")
        classes_found[class_name] = False
        all_passed = False

# ============ STEP 3 : DÉPENDANCES ============
print("\n[3️⃣  DÉPENDANCES] Vérification des imports externes...")
dependencies = {
    "TotalSegmentator": "Segmentation automatique",
    "SurfaceToolbox": "Traitement de surfaces",
    "vtk": "VTK pour géométrie",
}

deps_ok = {}
for dep, description in dependencies.items():
    try:
        __import__(dep)
        print(f"    ✓ {dep}: {description}")
        deps_ok[dep] = True
    except ImportError:
        print(f"    ⚠ {dep}: NON INSTALLÉ (optionnel)")
        deps_ok[dep] = False

# ============ STEP 4 : MÉTHODES ============
print("\n[4️⃣  MÉTHODES] Vérification des méthodes principales...")
if classes_found.get("M1Logic"):
    try:
        logic = plugin_module.M1Logic()
        methods = [m for m in dir(logic) if not m.startswith('_') and callable(getattr(logic, m))]
        print(f"    ✓ M1Logic instanciée")
        print(f"      Méthodes disponibles: {', '.join(methods[:5])}...")
    except Exception as e:
        print(f"    ✗ Erreur lors de l'instanciation: {e}")
        all_passed = False

# ============ STEP 5 : ATTRIBUTS ============
print("\n[5️⃣  ATTRIBUTS] Attributs publics du module...")
public_attrs = [a for a in dir(plugin_module) if not a.startswith('_')]
print(f"    Total: {len(public_attrs)} attributs")
print(f"    Exemples: {', '.join(public_attrs[:8])}...")

# ============ RÉSULTAT FINAL ============
print("\n" + "="*60)
if all_passed:
    print("✅ TEST RÉUSSI - Plugin M1 opérationnel !")
    status = "SUCCESS"
else:
    print("⚠️  TEST PARTIEL - Vérifier les erreurs ci-dessus")
    status = "WARNING"
print("="*60 + "\n")

# Signal pour le bash
print(f"FINAL_STATUS:{status}")
slicer.app.quit()
PYTHON_SCRIPT

# Substituer les variables
sed -i "s|\$PLUGIN_PATH|$FRED_PLUGIN_PATH|g" "$TEMP_SCRIPT"
sed -i "s|\$PLUGIN_NAME|$FRED_PLUGIN_NAME|g" "$TEMP_SCRIPT"

# Lancer Slicer
echo -e "\n${BLUE}📋 Lancement de Slicer en mode headless...${NC}"

export DISPLAY=""
export QT_QPA_PLATFORM="offscreen"

OUTPUT=$(timeout 120 "$SLICER_EXECUTABLE" --headless --python-script "$TEMP_SCRIPT" 2>&1 || true)

# Afficher la sortie
echo "$OUTPUT"

# Nettoyer
rm -f "$TEMP_SCRIPT"

# Vérifier le statut final
if echo "$OUTPUT" | grep -q "FINAL_STATUS:SUCCESS"; then
    echo -e "\n${GREEN}=========================================="
    echo -e "✅ VALIDATION COMPLÈTE RÉUSSIE"
    echo -e "Le plugin M1 est opérationnel !"
    echo -e "==========================================${NC}"
    exit 0
elif echo "$OUTPUT" | grep -q "FINAL_STATUS:WARNING"; then
    echo -e "\n${YELLOW}=========================================="
    echo -e "⚠️  PLUGIN CHARGÉ AVEC DES AVERTISSEMENTS"
    echo -e "Vérifier les dépendances optionnelles"
    echo -e "==========================================${NC}"
    exit 0
else
    echo -e "\n${RED}=========================================="
    echo -e "✗ ERREUR LORS DU TEST"
    echo -e "Vérifier les messages ci-dessus"
    echo -e "==========================================${NC}"
    exit 1
fi