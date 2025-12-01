def oninitializationbutton(self) -> None:
        
        #Check Volume entry
        masterVolumeNode = self.ui.inputSelector.currentNode()
        if masterVolumeNode is None:
            print("no volume")
            return
        
        #Check if MedisystSegmentation exists
        try:
            MedisystSegmentation=slicer.util.getNode("MedisystSegmentation")
        except:
            MedisystSegmentation = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentationNode")
            MedisystSegmentation.SetName("MedisystSegmentation") 
            MedisystSegmentation.CreateDefaultDisplayNodes()
            MedisystSegmentation.SetReferenceImageGeometryParameterFromVolumeNode(masterVolumeNode)
        
        MedisystSegmentation.GetSegmentation().RemoveSegment("skinMedisyst")
        
        _subset = ["liver","heart","rib_left_1","rib_left_2","rib_left_3","rib_left_4","rib_left_5","rib_left_6","rib_left_7","rib_left_8","rib_left_9","rib_left_10","rib_left_11","rib_left_12","rib_right_1","rib_right_2","rib_right_3","rib_right_4","rib_right_5","rib_right_6","rib_right_7","rib_right_8","rib_right_9","rib_right_10","rib_right_11","rib_right_12","costal_cartilages","sternum","hip_left","hip_right","vertebrae_S1","vertebrae_L5","vertebrae_L4","vertebrae_L3","vertebrae_L2","vertebrae_L1","vertebrae_T12","vertebrae_T11","vertebrae_T10","vertebrae_T9","vertebrae_T8","vertebrae_T7","vertebrae_T6","vertebrae_T5","vertebrae_T4","vertebrae_T3","vertebrae_T2","vertebrae_T1","vertebrae_C7","vertebrae_C6","vertebrae_C5","vertebrae_C4","vertebrae_C3","vertebrae_C2","vertebrae_C1"]
        
        TotalSegmentatorLogic().process(masterVolumeNode,MedisystSegmentation, fast=True, cpu=True, task=None, subset=_subset, interactive=False, sequenceBrowserNode=None)
        
        #Perform division between bones & MedisystSegmentation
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
        BonessegmentationNode.CopyContent(MedisystSegmentation)
        
        #Only bones remain
        BonessegmentationNode.GetSegmentation().RemoveSegment("liver")
        BonessegmentationNode.GetSegmentation().RemoveSegment("heart")

        #Only heart & liver remain
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_1")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_2")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_3")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_4")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_5")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_6")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_7")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_8")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_9")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_10")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_11")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_left_12")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_1")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_2")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_3")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_4")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_5")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_6")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_7")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_8")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_9")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_10")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_11")
        MedisystSegmentation.GetSegmentation().RemoveSegment("rib_right_12")
        MedisystSegmentation.GetSegmentation().RemoveSegment("costal_cartilages")
        MedisystSegmentation.GetSegmentation().RemoveSegment("sternum")
        MedisystSegmentation.GetSegmentation().RemoveSegment("hip_left")
        MedisystSegmentation.GetSegmentation().RemoveSegment("hip_right")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_S1")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_L5")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_L4")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_L3")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_L2")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_L1")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T12")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T11")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T10")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T9")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T8")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T7")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T6")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T5")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T4")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T3")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T2")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_T1")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_C7")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_C6")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_C5")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_C4")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_C3")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_C2")
        MedisystSegmentation.GetSegmentation().RemoveSegment("vertebrae_C1")
        
        #Create skin
        segmentEditorWidget = slicer.qMRMLSegmentEditorWidget()
        segmentEditorWidget.setMRMLScene(slicer.mrmlScene)
    
        segmentEditorNode = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLSegmentEditorNode")
        MedisystSegmentation.GetSegmentation().AddEmptySegment("skinMedisyst")
        segmentEditorWidget.setMRMLSegmentEditorNode(segmentEditorNode)
        segmentEditorWidget.setSegmentationNode(MedisystSegmentation)
        segmentEditorWidget.setSourceVolumeNode(masterVolumeNode)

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
        MedisystSegmentation.CreateClosedSurfaceRepresentation()

        
