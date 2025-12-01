# --- Standard library ---
import logging
import os
import re
import ssl
import shutil
import time
import random
import string
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Annotated, Optional

# --- Third-party / VTK ---
import vtk  # requis par Slicer pour certaines classes VTK

# --- Slicer core ---
import slicer
import slicer.util
from slicer.i18n import tr as _, translate
from slicer.ScriptedLoadableModule import (
    ScriptedLoadableModule,
    ScriptedLoadableModuleWidget,
    ScriptedLoadableModuleLogic,
    ScriptedLoadableModuleTest,
)
from slicer.util import VTKObservationMixin
from slicer.parameterNodeWrapper import parameterNodeWrapper, WithinRange
from slicer import vtkMRMLScalarVolumeNode, vtkMRMLSegmentationNode

# --- Slicer extensions (si installées) ---
# TotalSegmentator : si tu l’utilises partout, garde l’import ici,
# sinon préfère un import local dans la fonction qui l’emploie.
from TotalSegmentator import TotalSegmentatorLogic

import SurfaceToolbox  # idem : peut être importé localement si optionnel

# --- Réseau / FTP ---
from ftplib import FTP_TLS

#
# M1
#


class M1(ScriptedLoadableModule):
    """Uses ScriptedLoadableModule base class, available at:
    https://github.com/Slicer/Slicer/blob/main/Base/Python/slicer/ScriptedLoadableModule.py
    """

    def __init__(self, parent):
        ScriptedLoadableModule.__init__(self, parent)
        self.parent.title = _("Percisio")  # TODO: make this more human readable by adding spaces
        # TODO: set categories (folders where the module shows up in the module selector)
        self.parent.categories = [translate("qSlicerAbstractCoreModule", "Examples")]
        self.parent.dependencies = []  # TODO: add here list of module names that this module requires
        self.parent.contributors = ["flesage (AnyWare Corp.)"]  # TODO: replace with "Firstname Lastname (Organization)"
        # TODO: update with short description of the module and a link to online module documentation
        # _() function marks text as translatable to other languages
        self.parent.helpText = _("""
This is an example of scripted loadable module bundled in an extension.
See more information in <a href="https://github.com/organization/projectname#M1">module documentation</a>.
""")
        # TODO: replace with organization, grant and thanks
        self.parent.acknowledgementText = _("""
This file was originally developed by Jean-Christophe Fillion-Robin, Kitware Inc., Andras Lasso, PerkLab,
and Steve Pieper, Isomics, Inc. and was partially funded by NIH grant 3P41RR013218-12S1.
""")

        # Additional initialization step after application startup is complete
        slicer.app.connect("startupCompleted()", registerSampleData)


#
# Register sample data sets in Sample Data module
#


def registerSampleData():
    """Add data sets to Sample Data module."""
    # It is always recommended to provide sample data for users to make it easy to try the module,
    # but if no sample data is available then this method (and associated startupCompeted signal connection) can be removed.

    import SampleData

    iconsPath = os.path.join(os.path.dirname(__file__), "Resources/Icons")

    # To ensure that the source code repository remains small (can be downloaded and installed quickly)
    # it is recommended to store data sets that are larger than a few MB in a Github release.

    # M11
    SampleData.SampleDataLogic.registerCustomSampleDataSource(
        # Category and sample name displayed in Sample Data module
        category="M1",
        sampleName="M11",
        # Thumbnail should have size of approximately 260x280 pixels and stored in Resources/Icons folder.
        # It can be created by Screen Capture module, "Capture all views" option enabled, "Number of images" set to "Single".
        thumbnailFileName=os.path.join(iconsPath, "M11.png"),
        # Download URL and target file name
        uris="https://github.com/Slicer/SlicerTestingData/releases/download/SHA256/998cb522173839c78657f4bc0ea907cea09fd04e44601f17c82ea27927937b95",
        fileNames="M11.nrrd",
        # Checksum to ensure file integrity. Can be computed by this command:
        #  import hashlib; print(hashlib.sha256(open(filename, "rb").read()).hexdigest())
        checksums="SHA256:998cb522173839c78657f4bc0ea907cea09fd04e44601f17c82ea27927937b95",
        # This node name will be used when the data set is loaded
        nodeNames="M11",
    )

    # M12
    SampleData.SampleDataLogic.registerCustomSampleDataSource(
        # Category and sample name displayed in Sample Data module
        category="M1",
        sampleName="M12",
        thumbnailFileName=os.path.join(iconsPath, "M12.png"),
        # Download URL and target file name
        uris="https://github.com/Slicer/SlicerTestingData/releases/download/SHA256/1a64f3f422eb3d1c9b093d1a18da354b13bcf307907c66317e2463ee530b7a97",
        fileNames="M12.nrrd",
        checksums="SHA256:1a64f3f422eb3d1c9b093d1a18da354b13bcf307907c66317e2463ee530b7a97",
        # This node name will be used when the data set is loaded
        nodeNames="M12",
    )


#
# M1ParameterNode
#


@parameterNodeWrapper
class M1ParameterNode:
    """
    The parameters needed by module.

    inputVolume - The volume to threshold.
    imageThreshold - The value at which to threshold the input volume.
    invertThreshold - If true, will invert the threshold.
    thresholdedVolume - The output volume that will contain the thresholded volume.
    invertedVolume - The output volume that will contain the inverted thresholded volume.
    """

    inputVolume: vtkMRMLScalarVolumeNode
    imageThreshold: Annotated[float, WithinRange(-100, 500)] = 100
    invertThreshold: bool = False
    thresholdedVolume: vtkMRMLScalarVolumeNode
    invertedVolume: vtkMRMLScalarVolumeNode


#
# M1Widget
#


class M1Widget(ScriptedLoadableModuleWidget, VTKObservationMixin):
    """Uses ScriptedLoadableModuleWidget base class, available at:
    https://github.com/Slicer/Slicer/blob/main/Base/Python/slicer/ScriptedLoadableModule.py
    """
    
    
    
    def __init__(self, parent=None) -> None:
        """Called when the user opens the module the first time and the widget is initialized."""
        ScriptedLoadableModuleWidget.__init__(self, parent)
        VTKObservationMixin.__init__(self)  # needed for parameter node observation
        self.logic = None
        self._parameterNode = None
        self._parameterNodeGuiTag = None

    def setup(self) -> None:
        """Called when the user opens the module the first time and the widget is initialized."""
        ScriptedLoadableModuleWidget.setup(self)

        # Load widget from .ui file (created by Qt Designer).
        # Additional widgets can be instantiated manually and added to self.layout.
        uiWidget = slicer.util.loadUI(self.resourcePath("UI/M1.ui"))
        self.layout.addWidget(uiWidget)
        self.ui = slicer.util.childWidgetVariables(uiWidget)

        # Set scene in MRML widgets. Make sure that in Qt designer the top-level qMRMLWidget's
        # "mrmlSceneChanged(vtkMRMLScene*)" signal in is connected to each MRML widget's.
        # "setMRMLScene(vtkMRMLScene*)" slot.
        uiWidget.setMRMLScene(slicer.mrmlScene)

        # Create logic class. Logic implements all computations that should be possible to run
        # in batch mode, without a graphical user interface.
        self.logic = M1Logic()

        # Connections

        # These connections ensure that we update parameter node when scene is closed
        self.addObserver(slicer.mrmlScene, slicer.mrmlScene.StartCloseEvent, self.onSceneStartClose)
        self.addObserver(slicer.mrmlScene, slicer.mrmlScene.EndCloseEvent, self.onSceneEndClose)


        # Buttons
        #self.ui.applyButton.connect("clicked(bool)", self.onApplyButton)
        self.ui.initialization.connect('clicked(bool)', self.oninitializationbutton)
        self.ui.createsphere.connect('clicked(bool)', self.oncreatesphere)
        self.ui.donebutton.connect('clicked(bool)', self.ondonebutton)
        
        self.ui.EraseSegmentButton.connect('clicked(bool)', self.onEraseSegmentButton)
        
        self.ui.TrajectoryButton.connect('clicked(bool)', self.onTrajectoryButton)
        
        self.ui.torsocreateButton.connect('clicked(bool)', self.ontorsocreateButton)
        self.ui.torsoeraseButton.connect('clicked(bool)', self.ontorsoeraseButton)
        self.ui.exporttorsoButton.connect('clicked(bool)', self.onexporttorsoButton)
        
        
        self.ui.getexport.connect('clicked(bool)', self.onexport)

        self.ui.MRMLNodeComboBox.connect( "currentNodeChanged (vtkMRMLNode *)", self.say_hello)
        	

        # Make sure parameter node is initialized (needed for module reload)
        self.initializeParameterNode()
    
    @staticmethod
    def addSphere( name, centerRAS, radius_mm=5.0, color=(1,0,0), parent=None) -> None:
        src = vtk.vtkSphereSource()
        src.SetCenter(*centerRAS)
        src.SetRadius(radius_mm)
        src.SetPhiResolution(32)
        src.SetThetaResolution(32)
        src.Update()

        model = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLModelNode', name)
        model.SetAndObservePolyData(src.GetOutput())
        disp = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLModelDisplayNode', name+'Display')
        disp.SetColor(*color)
        disp.SetOpacity(1.0)
        model.SetAndObserveDisplayNodeID(disp.GetID())
        if parent:
            model.SetAndObserveTransformNodeID(parent.GetID())
        return model
    
    @staticmethod
    def place_torso_spheres_grouped(shoulders_cm, hips_cm, height_cm,
                                centerRAS=(0.0, 0.0, 0.0),
                                sphere_radius_mm=6.0):
        """
        Place 4 sphères (épaules et hanches) sous un même transform parent
        pour déplacer le groupe facilement en X/Y/Z dans Slicer.
        """
        # Création du transform parent
        group_transform = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTransformNode', 'TorsoSpheres_Transform')

        # conversions en mm
        sh_mm = shoulders_cm * 10.0
        hip_mm = hips_cm * 10.0
        h_mm   = height_cm * 10.0

        cx, cy, cz = centerRAS
        right_shoulder = (cx + sh_mm/2.0, cy, cz)
        left_shoulder  = (cx - sh_mm/2.0, cy, cz)
        z_hips = cz - h_mm
        right_hip = (cx + hip_mm/2.0, cy, z_hips)
        left_hip  = (cx - hip_mm/2.0, cy, z_hips)

        # Ajout des sphères avec le même parent
        M1Widget.addSphere("Shoulder_R", right_shoulder, sphere_radius_mm, (1,0,0), group_transform)
        M1Widget.addSphere("Shoulder_L", left_shoulder,  sphere_radius_mm, (0,1,0), group_transform)
        M1Widget.addSphere("Hip_R",      right_hip,      sphere_radius_mm, (0,0,1), group_transform)
        M1Widget.addSphere("Hip_L",      left_hip,       sphere_radius_mm, (1,1,0), group_transform)

        print("Transform node créé : 'TorsoSpheres_Transform'. Déplace-le dans le module Transforms.")    
        
        
        
    # EXPORT TORSO
    ##############

    NODES = ["Shoulder_R","Shoulder_L","Hip_R","Hip_L"]

    @staticmethod
    def apply_matrix_point(m: vtk.vtkMatrix4x4, p):
        return [
            m.GetElement(0,0)*p[0] + m.GetElement(0,1)*p[1] + m.GetElement(0,2)*p[2] + m.GetElement(0,3),
            m.GetElement(1,0)*p[0] + m.GetElement(1,1)*p[1] + m.GetElement(1,2)*p[2] + m.GetElement(1,3),
            m.GetElement(2,0)*p[0] + m.GetElement(2,1)*p[1] + m.GetElement(2,2)*p[2] + m.GetElement(2,3),
        ]

    @staticmethod
    def world_center_RAS_mm(modelNode):
        """Centre du maillage en coordonnées monde (RAS, mm), en tenant compte des transforms parents."""
        pd = modelNode.GetPolyData()
        if not pd or pd.GetNumberOfPoints() == 0:
            return None
        cx, cy, cz = pd.GetCenter()
        m = vtk.vtkMatrix4x4()
        tn = modelNode.GetParentTransformNode()
        (tn.GetMatrixTransformToWorld(m) if tn else m.Identity())
        return M1Widget.apply_matrix_point(m, [float(cx), float(cy), float(cz)])
    
    @staticmethod
    def export_torso_spheres_xml_abs(filepath: str, nodeNames=NODES):
        root = ET.Element("TorsoSpheres")
        for name in nodeNames:
            try:
                node = slicer.util.getNode(name)
            except Exception:
                ET.SubElement(root, "Sphere", name=name, present="false")
                continue
            p = M1Widget.world_center_RAS_mm(node)
            if p is None:
                ET.SubElement(root, "Sphere", name=name, present="false", reason="empty-polydata")
                continue
            sph = ET.SubElement(root, "Sphere", name=name, present="true")
            ET.SubElement(sph, "PositionRASmm").text = f"{p[0]:.3f} {p[1]:.3f} {p[2]:.3f}"
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        ET.ElementTree(root).write(filepath, encoding="utf-8", xml_declaration=True)
        print(f"[OK] Export XML (positions absolues) -> {filepath}")
        
    def onexporttorsoButton(self) -> None:
        missing = [n for n in M1Widget.NODES if not slicer.util.getNode(n)]
        if missing:
            slicer.util.errorDisplay(f"Nœuds manquants : {', '.join(missing)}")
            logging.error(f"Export annulé : nœuds manquants -> {missing}")
            return
        M1Widget.export_torso_spheres_xml_abs(r"C:\\tmp\\torso_spheres_abs.xml")

    def onEraseSegmentButton(self) -> None:
        segmentation = self.ui.MRMLNodeComboBox.currentNode()
        tt = self.ui.SegmentsTableView.selectedSegmentIDs()[0]
        segmentation.GetSegmentation().RemoveSegment(tt)
        
        
    def onTrajectoryButton(self) -> None:
        segmentation = self.ui.MRMLNodeComboBox.currentNode()
        tt = self.ui.SegmentsTableView.selectedSegmentIDs()[0]
        aa= segmentation.GetSegmentCenterRAS(tt)
        print(aa)
        a=slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsLineNode")
        a.SetName(tt)
        position2 = [x + 50 for x in aa]
        a.SetLineStartPosition(aa)
        a.SetLineEndPosition(position2)
        
    def ontorsocreateButton(self) -> None:
        M1Widget.place_torso_spheres_grouped(30.66, 17.90, 44.34,
                            (0,0,0), 6.0)
        
    def ontorsoeraseButton(self) -> None:
        tn = slicer.util.getNode('TorsoSpheres_Transform')
        if not tn:
            print("Aucun transform 'TorsoSpheres_Transform' trouvé.")
            return

        toDelete = []
        for n in slicer.util.getNodesByClass('vtkMRMLTransformableNode'):
            if n.GetParentTransformNode() == tn:
                toDelete.append(n)

        toDelete.append(tn)  # on supprime aussi le transform parent

        for n in toDelete:
            slicer.mrmlScene.RemoveNode(n)

        print(f"{len(toDelete)} nœuds supprimés (incluant le transform parent).")


        
    def ondonebutton(self) -> None:
        segmentEditorWidgetSphere.delete()
        effectSphere.delete()
        
        
    def oncreatesphere(self) -> None:
        global segmentEditorWidgetSphere 
        segmentEditorWidgetSphere = slicer.qMRMLSegmentEditorWidget()
        segmentEditorWidgetSphere.setMRMLScene(slicer.mrmlScene)
        segmentEditorNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentEditorNode")
        segmentEditorNode.SetOverwriteMode(slicer.vtkMRMLSegmentEditorNode.OverwriteNone) #to test
        segmentEditorWidgetSphere.setMRMLSegmentEditorNode(segmentEditorNode)
        segmentationNode=slicer.util.getNode("PercisioSegmentation")
        target_name = "Target_" + self.ui.lineEdit_target.text
        tt = segmentationNode.GetSegmentation().AddEmptySegment(target_name)
        segmentEditorWidgetSphere.setSegmentationNode(segmentationNode)
        masterVolumeNode = self.ui.inputSelector.currentNode()
        segmentEditorWidgetSphere.setSourceVolumeNode(masterVolumeNode)
        segmentEditorWidgetSphere.setActiveEffectByName("Paint")
        global effectSphere
        effectSphere = segmentEditorWidgetSphere.activeEffect()
        isSphere = effectSphere.integerParameter("BrushSphere")
        effectSphere.setCommonParameter("BrushSphere", 0 if isSphere else 1)
        isEditIn3DViews = effectSphere.integerParameter("EditIn3DViews")
        effectSphere.setCommonParameter("EditIn3DViews", 0 if isEditIn3DViews else 1)
        while (segmentEditorWidgetSphere.currentSegmentID() != tt):
            segmentEditorWidgetSphere.selectNextSegment()
            
        #crosshairNode=slicer.util.getNode("Crosshair")
        #crosshairNode.AddObserver(slicer.vtkMRMLCrosshairNode.CursorPositionModifiedEvent, self.onMouseMoved)    
        
        effectSphere.toto()  ## sinon l'effet ne prend pas effet
        
        

        

    def onMouseMoved(observer,eventid,t):
        ras=[0,0,0]
        slicer.util.getNode("Crosshair").GetCursorPositionRAS(ras)
        #print(ras)
        
    def say_hello(self) -> None:
        self.ui.SegmentsTableView.setMRMLScene(slicer.mrmlScene)
        input = self.ui.MRMLNodeComboBox.currentNodeID
        self.ui.SegmentsTableView.setSegmentationNode(slicer.mrmlScene.GetNodeByID(input))
        
        self.ui.SegmentationShow3DButton.setSegmentationNode(slicer.mrmlScene.GetNodeByID(input))

    def cleanup(self) -> None:
        """Called when the application closes and the module widget is destroyed."""
        self.removeObservers()

    def enter(self) -> None:
        """Called each time the user opens this module."""
        # Make sure parameter node exists and observed
        self.initializeParameterNode()

    def exit(self) -> None:
        """Called each time the user opens a different module."""
        # Do not react to parameter node changes (GUI will be updated when the user enters into the module)
        if self._parameterNode:
            self._parameterNode.disconnectGui(self._parameterNodeGuiTag)
            self._parameterNodeGuiTag = None
            self.removeObserver(self._parameterNode, vtk.vtkCommand.ModifiedEvent, self._checkCanApply)

    def onSceneStartClose(self, caller, event) -> None:
        """Called just before the scene is closed."""
        # Parameter node will be reset, do not use it anymore
        self.setParameterNode(None)

    def onSceneEndClose(self, caller, event) -> None:
        """Called just after the scene is closed."""
        # If this module is shown while the scene is closed then recreate a new parameter node immediately
        if self.parent.isEntered:
            self.initializeParameterNode()

    def initializeParameterNode(self) -> None:
        """Ensure parameter node exists and observed."""
        # Parameter node stores all user choices in parameter values, node selections, etc.
        # so that when the scene is saved and reloaded, these settings are restored.
        self.setParameterNode(self.logic.getParameterNode())

        # Select default input nodes if nothing is selected yet to save a few clicks for the user
        if not self._parameterNode.inputVolume:
            firstVolumeNode = slicer.mrmlScene.GetFirstNodeByClass("vtkMRMLScalarVolumeNode")
            if firstVolumeNode:
              self._parameterNode.inputVolume = firstVolumeNode

    def setParameterNode(self, inputParameterNode: Optional[M1ParameterNode]) -> None:
        """
        Set and observe parameter node.
        Observation is needed because when the parameter node is changed then the GUI must be updated immediately.
        """

        if self._parameterNode:
            self._parameterNode.disconnectGui(self._parameterNodeGuiTag)
            self.removeObserver(self._parameterNode, vtk.vtkCommand.ModifiedEvent, self._checkCanApply)
        self._parameterNode = inputParameterNode
        if self._parameterNode:
            # Note: in the .ui file, a Qt dynamic property called "SlicerParameterName" is set on each
            # ui element that needs connection.
            self._parameterNodeGuiTag = self._parameterNode.connectGui(self.ui)
            self.addObserver(self._parameterNode, vtk.vtkCommand.ModifiedEvent, self._checkCanApply)
            self._checkCanApply()

    def _checkCanApply(self, caller=None, event=None) -> None:
        self.ui.initialization.enabled = True

    def oninitialization(self) -> None:
        """Run processing when user clicks "Apply" button."""
        print("TODO")
        #with slicer.util.tryWithErrorDisplay(_("Failed to compute results."), waitCursor=True):
            # Compute output
           #  self.logic.process(self.ui.inputSelector.currentNode(), self.ui.outputSelector.currentNode(),
                       #         self.ui.imageThresholdSliderWidget.value, self.ui.invertOutputCheckBox.checked)

            # Compute inverted output (if needed)
           #  if self.ui.invertedOutputSelector.currentNode():
                # If additional output volume is selected then result with inverted threshold is written there
              #   self.logic.process(self.ui.inputSelector.currentNode(), self.ui.invertedOutputSelector.currentNode(),
                                  #  self.ui.imageThresholdSliderWidget.value, not self.ui.invertOutputCheckBox.checked, showResult=False)

    def oninitializationbutton(self) -> None:
        
        #Check Volume entry
        masterVolumeNode = self.ui.inputSelector.currentNode()
        if masterVolumeNode is None:
            print("no volume")
            return
        
        #Check if PercisioSegmentation exists
        try:
            PercisioSegmentation=slicer.util.getNode("PercisioSegmentation")
        except:
            PercisioSegmentation = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentationNode")
            PercisioSegmentation.SetName("PercisioSegmentation") 
            PercisioSegmentation.CreateDefaultDisplayNodes()
            PercisioSegmentation.SetReferenceImageGeometryParameterFromVolumeNode(masterVolumeNode)
        
        PercisioSegmentation.GetSegmentation().RemoveSegment("skinPercisio")
        
        _subset = ["liver","heart","rib_left_1","rib_left_2","rib_left_3","rib_left_4","rib_left_5","rib_left_6","rib_left_7","rib_left_8","rib_left_9","rib_left_10","rib_left_11","rib_left_12","rib_right_1","rib_right_2","rib_right_3","rib_right_4","rib_right_5","rib_right_6","rib_right_7","rib_right_8","rib_right_9","rib_right_10","rib_right_11","rib_right_12","costal_cartilages","sternum","hip_left","hip_right","vertebrae_S1","vertebrae_L5","vertebrae_L4","vertebrae_L3","vertebrae_L2","vertebrae_L1","vertebrae_T12","vertebrae_T11","vertebrae_T10","vertebrae_T9","vertebrae_T8","vertebrae_T7","vertebrae_T6","vertebrae_T5","vertebrae_T4","vertebrae_T3","vertebrae_T2","vertebrae_T1","vertebrae_C7","vertebrae_C6","vertebrae_C5","vertebrae_C4","vertebrae_C3","vertebrae_C2","vertebrae_C1"]
        
        TotalSegmentatorLogic().process(masterVolumeNode,PercisioSegmentation, fast=False, cpu=True, task=None, subset=None, interactive=False, sequenceBrowserNode=None)
        
        #Perform division between bones & PercisioSegmentation
        BonessegmentationNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentationNode")
        BonessegmentationNode.SetName("bones") 
        BonessegmentationNode.CreateDefaultDisplayNodes()
        segmentEditorWidget = slicer.qMRMLSegmentEditorWidget()
        segmentEditorWidget.setMRMLScene(slicer.mrmlScene)
        segmentEditorNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentEditorNode")
        BonessegmentationNode.GetSegmentation().AddEmptySegment("toto") #obligatoir pour que ça marche
        segmentEditorWidget.setMRMLSegmentEditorNode(segmentEditorNode)
        segmentEditorWidget.setSegmentationNode(BonessegmentationNode)
        segmentEditorWidget.setSourceVolumeNode(masterVolumeNode)
        BonessegmentationNode.CopyContent(PercisioSegmentation)
        
        #Only bones remain
        BonessegmentationNode.GetSegmentation().RemoveSegment("liver")
        BonessegmentationNode.GetSegmentation().RemoveSegment("heart")

        #Only heart & liver remain
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_1")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_2")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_3")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_4")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_5")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_6")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_7")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_8")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_9")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_10")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_11")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_left_12")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_1")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_2")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_3")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_4")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_5")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_6")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_7")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_8")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_9")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_10")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_11")
        PercisioSegmentation.GetSegmentation().RemoveSegment("rib_right_12")
        PercisioSegmentation.GetSegmentation().RemoveSegment("costal_cartilages")
        #PercisioSegmentation.GetSegmentation().RemoveSegment("sternum")
        #PercisioSegmentation.GetSegmentation().RemoveSegment("hip_left")
        #PercisioSegmentation.GetSegmentation().RemoveSegment("hip_right")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_S1")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_L5")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_L4")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_L3")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_L2")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_L1")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T12")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T11")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T10")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T9")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T8")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T7")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T6")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T5")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T4")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T3")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T2")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_T1")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_C7")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_C6")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_C5")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_C4")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_C3")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_C2")
        PercisioSegmentation.GetSegmentation().RemoveSegment("vertebrae_C1")

        #Create skin
        segmentEditorWidget = slicer.qMRMLSegmentEditorWidget()
        segmentEditorWidget.setMRMLScene(slicer.mrmlScene)
    
        segmentEditorNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentEditorNode")
        segmentEditorNode.SetOverwriteMode(slicer.vtkMRMLSegmentEditorNode.OverwriteNone)
        PercisioSegmentation.GetSegmentation().AddEmptySegment("skinPercisio")
        segmentEditorWidget.setMRMLSegmentEditorNode(segmentEditorNode)
        segmentEditorWidget.setSegmentationNode(PercisioSegmentation)
        segmentEditorWidget.setSourceVolumeNode(masterVolumeNode)
        while (segmentEditorWidget.currentSegmentID() != "skinPercisio"):
            i=1         #TODO : pb with intend????
            segmentEditorWidget.selectNextSegment()

            
        segmentEditorWidget.setActiveEffectByName("Threshold")
        effect = segmentEditorWidget.activeEffect()
        effect.setParameter("MinimumThreshold","-603.43")
        effect.setParameter("MaximumThreshold","3141")
        effect.self().onApply()
        
        segmentEditorWidget.setActiveEffectByName("Islands")
        effect = segmentEditorWidget.activeEffect()
        effect.setParameter("Operation", "KEEP_LARGEST_ISLAND")
        effect.self().onApply()
        
        segmentEditorWidget = None
        slicer.mrmlScene.RemoveNode(segmentEditorNode)
        PercisioSegmentation.CreateClosedSurfaceRepresentation()

    def onexport(self) -> None:
          
        try:
            seg = slicer.util.getNode("PercisioSegmentation")
        except:
            print("No PercisioSegmentation node")
            return
        
        try:
            seg_bones = slicer.util.getNode("bones")
        except:
            print("No bones node")
            return       
        
        # Purge bones : remove empty segment
        shNode = slicer.mrmlScene.GetSubjectHierarchyNode()
        seg_bones_segmentation = seg_bones.GetSegmentation()
        nb_bones =  seg_bones_segmentation.GetNumberOfSegments()
        remove_list = []
        for i in range(nb_bones):
            m =  seg_bones_segmentation.GetNthSegment(i)
            aa =  seg_bones_segmentation.GetSegmentIdBySegmentName(m.GetName())
            tt = slicer.util.arrayFromSegmentBinaryLabelmap(seg_bones, aa).max()
            if ( tt == 0 ):
                remove_list += [aa]
        for segment_to_remove in remove_list:
             seg_bones_segmentation.RemoveSegment(segment_to_remove)
        
        path_to_directory = 'c:/tmp/percisio_export'

        try:
            shutil.rmtree(path_to_directory)
            print(f"Le répertoire {path_to_directory} a été supprimé avec succès.")
        except Exception as e:
            print(f"Une erreur s'est produite : {e}")
            
        # Percisio is the folder where model will be saved
        # first Percisio is removed
        folderID = shNode.GetItemByName("Percisio")
        if (folderID != 0):
            shNode.RemoveItem(folderID, True, True)
        
        # Percisio is created empty
        shNode = slicer.modules.subjecthierarchy.logic().GetSubjectHierarchyNode()
        SceneID = shNode.GetSceneItemID()
        folderNum = shNode.CreateFolderItem(SceneID, "Percisio")
        slicer.modules.segmentations.logic().ExportAllSegmentsToModels(seg,folderNum)
        slicer.modules.segmentations.logic().ExportAllSegmentsToModels(seg_bones,folderNum)
        
        surfaceToolboxLogic = SurfaceToolbox.SurfaceToolboxLogic()

        # export PercisioSegmentation in models
        nb = seg.GetSegmentation().GetNumberOfSegments()
        for i in range(nb):
            m = seg.GetSegmentation().GetNthSegment(i)
            model = slicer.util.getNode(m.GetName())
            print(model.GetName())
            if m.GetName() == "skinPercisio":
                surfaceToolboxLogic.clean(model,model)
                surfaceToolboxLogic.decimate(model,model,0.95)
                surfaceToolboxLogic.fillHoles(model,model,1000)
                surfaceToolboxLogic.extractLargestConnectedComponent(model,model)
            else:
                surfaceToolboxLogic.clean(model,model)
                surfaceToolboxLogic.decimate(model,model,0.95)
            namestandardfile = convertstring(m.GetName(),False)
            print(path_to_directory+"/"+namestandardfile+".obj")
            slicer.util.saveNode(model, path_to_directory+"/"+namestandardfile+".obj" )
            
        # export bones in models
        nb_bones = seg_bones.GetSegmentation().GetNumberOfSegments()
        for i in range(nb_bones):
            m = seg_bones.GetSegmentation().GetNthSegment(i)
            model = slicer.util.getNode(m.GetName())
            print(model.GetName())
            surfaceToolboxLogic.clean(model,model)
            surfaceToolboxLogic.decimate(model,model,0.95)
            namestandardfile = convertstring(m.GetName(),False)
            print(path_to_directory+"/"+namestandardfile+".obj")
            slicer.util.saveNode(model, path_to_directory+"/"+namestandardfile+".obj" )
            
        ftps = FTP_TLS()
        
        # Connect to the FTP server
        ftps.connect("percisio.tech", 21)
        print("Connected to FTP server")
        
        username = self.ui.usernamelineEdit.text
        password = self.ui.passwordlineEdit.text    
        
        ftps.login(username, password)
        print("Logged in")

        ftps.prot_p() 
        print("TLS handshake completed and secured channels")
        
        ftps.set_pasv(True)
        
        r= generer_chaine_aleatoire()
        print(r)
        
        ftps.mkd(r)
        ftps.cwd(r)
        
        # FTPS PercisioSegmentation in models
        nb = seg.GetSegmentation().GetNumberOfSegments()
        for i in range(nb):
            m = seg.GetSegmentation().GetNthSegment(i)
            namestandardfile = convertstring(m.GetName(),False)
            chaine_obj =  path_to_directory+"/"+namestandardfile+".obj"
            print(chaine_obj)
            fileObject_target_obj = open(chaine_obj, "rb")
            print(storbinary(ftps,"STOR "+namestandardfile+".obj", fp=fileObject_target_obj))
            chaine_mtl =  path_to_directory+"/"+namestandardfile+".mtl"
            fileObject_target_mtl = open(chaine_mtl, "rb")
            print(storbinary(ftps,"STOR "+namestandardfile+".mtl", fp=fileObject_target_mtl))
            
        # FTPS bones in models   
        nb_bones = seg_bones.GetSegmentation().GetNumberOfSegments()
        for i in range(nb_bones):
            m = seg_bones.GetSegmentation().GetNthSegment(i)
            namestandardfile = convertstring(m.GetName(),False)
            chaine_obj =  path_to_directory+"/"+namestandardfile+".obj"
            print(chaine_obj)
            fileObject_target_obj = open(chaine_obj, "rb")
            print(storbinary(ftps,"STOR "+namestandardfile+".obj", fp=fileObject_target_obj))
            chaine_mtl =  path_to_directory+"/"+namestandardfile+".mtl"
            fileObject_target_mtl = open(chaine_mtl, "rb")
            print(storbinary(ftps,"STOR "+namestandardfile+".mtl", fp=fileObject_target_mtl))  
            

        # CC
        try:
            CC =slicer.util.getNode("CC")
            chaine_cc=  path_to_directory+"/CC.json"
            slicer.util.saveNode(CC, chaine_cc )
            fileObject_target_cc = open(chaine_cc, "rb")
            print(storbinary(ftps,"STOR CC.json", fp=fileObject_target_cc))
        except:
            print("No CC")

        # L
        a=slicer.util.getNodesByClass("vtkMRMLMarkupsLineNode")
        for node in a:
            print("Node Name:", node.GetName())
            chaine_L=  path_to_directory+"/"+node.GetName()+".json"
            slicer.util.saveNode(node, chaine_L )
            fileObject_target_L = open(chaine_L, "rb")
            print(storbinary(ftps,"STOR "+node.GetName()+".json", fp=fileObject_target_L))


        self.ui.idmodel.text = "Code : " + r
        ftps.quit()
        
        folderID = shNode.GetItemByName("Percisio")
        if (folderID != 0):
            shNode.RemoveItem(folderID, True, True)
        


def convertstring(value, allow_unicode=False):
    value = str(value)
    if allow_unicode:
        value = unicodedata.normalize('NFKC', value)
    else:
        value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode('ascii')
    value = re.sub(r'[^\w\s-]', '', value.lower())
    return re.sub(r'[-\s]+', '-', value).strip('-_')
        
    
        
def storbinary(self, cmd, fp, blocksize=8192, callback=None, rest=None):
  self.voidcmd('TYPE I')
  with self.transfercmd(cmd, rest) as conn:
    while 1:
      buf = fp.read(blocksize)
      if not buf: break
      conn.sendall(buf)
      if callback: callback(buf)
    # shutdown ssl layer
    if isinstance(conn, ssl.SSLSocket):
      # HACK: Instead of attempting unwrap the connection, pass here
      pass
  return self.voidresp()


def generer_chaine_aleatoire(longueur=6):
    caracteres = string.ascii_letters + string.digits  # Lettres majuscules, minuscules et chiffres
    return ''.join(random.choice(caracteres) for _ in range(longueur))

#
# M1Logic
#


class M1Logic(ScriptedLoadableModuleLogic):
    """This class should implement all the actual
    computation done by your module.  The interface
    should be such that other python code can import
    this class and make use of the functionality without
    requiring an instance of the Widget.
    Uses ScriptedLoadableModuleLogic base class, available at:
    https://github.com/Slicer/Slicer/blob/main/Base/Python/slicer/ScriptedLoadableModule.py
    """

    def __init__(self) -> None:
        """Called when the logic class is instantiated. Can be used for initializing member variables."""
        ScriptedLoadableModuleLogic.__init__(self)

    def getParameterNode(self):
        return M1ParameterNode(super().getParameterNode())

    def process(self) -> None:

        logging.info("Process TODO")


#
# M1Test
#


class M1Test(ScriptedLoadableModuleTest):
    """
    This is the test case for your scripted module.
    Uses ScriptedLoadableModuleTest base class, available at:
    https://github.com/Slicer/Slicer/blob/main/Base/Python/slicer/ScriptedLoadableModule.py
    """

    def setUp(self):
        """Do whatever is needed to reset the state - typically a scene clear will be enough."""
        slicer.mrmlScene.Clear()

    def runTest(self):
        """Run as few or as many tests as needed here."""
        self.setUp()
        self.test_M11()

    def test_M11(self):

        logging.info("Test TODO")
