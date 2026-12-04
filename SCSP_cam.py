import json
import os
import sys
import re
import numpy as np
from scipy.spatial.transform import Rotation as rot

cam_json='./002_yumeas_camera.json'
move_json='./002_yumeas_cameramove.json'

cam_list=""

#[moveid,campos[x,y,z],roll[x,y,z],zoom,focus]
move_list=[]
work_list=[]

with open(move_json, encoding='utf-8') as infile:
    data = json.load(infile)
    for block in data["cameraMoveData"]:
        pos=[]
        rot=[]
        for i in block["cameraPos"]:
            pos.append([i["x"],i["y"],i["z"]])
        for i in block["tiltPanRoll"]:
            rot.append([i["x"],i["y"],i["z"]]) 
        move_list.append([block["moveID"],pos,rot,block["zoom"],block["focus"]])
        #print("id:",block["moveID"],"| pos:",len(pos),"| rot:",len(rot),"| zoom:",len(block["zoom"]),"| focus:",len(block["focus"]))
        
with open(cam_json, encoding='utf-8') as infile:
    data = json.load(infile)
    for block in data["cameraWorkData"]:
        curve=[]
        for i in block["easing"]["m_Curve"]:
            curve.append([i["time"],i["value"],i["inSlope"],i["outSlope"]])
        offset=[block["offsetRotate"]["x"],block["offsetRotate"]["y"],block["offsetRotate"]["z"]]
        work_list.append([block["moveID"],block["objectList"],block["shootingType"],block["cameraType"],block["moveSpeed"],curve,offset])
        
        print("id:",block["moveID"],"| list:",block["objectList"],"| shootingType:",block["shootingType"],"| cameraType:",block["cameraType"],"| moveSpeed:",block["moveSpeed"],"| Curve:",len(curve))
        
