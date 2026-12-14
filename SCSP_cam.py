import os
import sys
import array,math,json

work_json='./002_yumeas_camera.json'
move_json='./002_yumeas_cameramove.json'




def data_to_vmd(name="NA",bone=[],facial=[],cam=[],light=[],shadow=[],ik=[]):
    def float_to_bytes(in_float):
        in_float=float(in_float)
        byte_array = array.array('f', [in_float])
        return byte_array.tobytes()

    def bytes_to_int(inbytes):
        return int.from_bytes(inbytes, byteorder='little', signed=False)

    def int_to_bytes(in_num:int,pad=4):
        in_num=int(in_num)
        return int.to_bytes(in_num,byteorder='little', signed=False,length=pad)

    def pad(pad_data,width):
        if width < len(pad_data):
            print("error")
        elif width == len(pad_data):
            return pad_data
        else:
            return pad_data+b'\x00'*(width-len(pad_data))
        
    if (len(cam)>0) or (len(light)>0) or (len(shadow)>0):
        print("Input is camera motion")
        name='カメラ・照明'
        if (len(bone)>0) or (len(facial)>0) or (len(ik)>0):
            print("Error:Input data have both bone/cam frame")
            exit()
    else:
        print("Input is bone motion")
    
    #Header
    out_data=b'Vocaloid Motion Data 0002\x00\x00\x00\x00\x00'
    #model name
    out_data=out_data+pad(name.encode('shift-jis'),20)
    #bone
    out_data=out_data+int_to_bytes(len(bone))
    for i in bone:
        in_rot=rot.from_euler('zxy',[i[5],i[6],i[7]],degrees=True)
        x,y,z,w=in_rot.as_quat(scalar_first=True)
        #name
        out_data=out_data+pad(i[0].encode('shift-jis'),15)
        #time
        out_data=out_data+int_to_bytes(i[1])
        #move
        out_data=out_data+float_to_bytes(i[2])+float_to_bytes(i[3])+float_to_bytes(i[4])
        #rot
        out_data=out_data+float_to_bytes(x)+float_to_bytes(y)+float_to_bytes(z)+float_to_bytes(w)
        #Interpolate curve
        for j in range(8,24):
            out_data=out_data+int_to_bytes(i[j])
            
    #facial
    out_data=out_data+int_to_bytes(len(facial))
    for i in facial:
        out_data=out_data+pad(i[0].encode('shift-jis'),15)+int_to_bytes(i[1])+float_to_bytes(i[2])

    #cam
    out_data=out_data+int_to_bytes(len(cam))
    for i in cam:
        #time
        out_data=out_data+int_to_bytes(i[0])+float_to_bytes(i[1])
        #move
        for j in range(2,5):
            out_data=out_data+float_to_bytes(i[j])
        #rotate (rad -x,y,z)
            out_data=out_data+float_to_bytes(-1*math.radians(i[5]))+float_to_bytes(math.radians(i[6]))+float_to_bytes(math.radians(i[7]))
        #curve
        for j in range(8,32):
            out_data=out_data+int_to_bytes(i[j],1)
        #fov
        out_data=out_data+int_to_bytes(i[32],1)
    
    #light
    out_data=out_data+int_to_bytes(len(light))
    for i in light:
        out_data=out_data+int_to_bytes(i[0])
        #rgb
        for j in range(1,7):
            out_data=out_data+float_to_bytes(i[j])
            
    #shadow
    out_data=out_data+int_to_bytes(len(shadow))
    for i in shadow:
        #time
        out_data=out_data+int_to_bytes(i[0])
        #mode
        out_data=out_data+int_to_bytes(i[1],1)
        #range
        out_data=out_data+float_to_bytes((10000-i[2])/100000)
        
    #ik
    out_data=out_data+int_to_bytes(len(ik))
    for i in ik:
        #time
        out_data=out_data+int_to_bytes(i[0])
        #ap
        out_data=out_data+int_to_bytes(i[1],1)
        out_data=out_data+int_to_bytes(len(i[2]))
        #single ik
        for j in i[2]:
            out_data=out_data+pad(j[0].encode('shift-jis'),20)+int_to_bytes(j[1],1)
        
    #print_byte(out_data)
    with open("out.vmd", "wb") as out_file:
        out_file.write(out_data)

def bezier(frame_in):
    #[frame,value,curve]
    if len(curve)>0:
        pass
    
    return frame_list





#data_to_vmd()

global cam_len
cam_len=""
global cam_end
cam_end=""


#[startFrame,objectList,shootingType,cameratype,moveID,easing(curve),moveTrace,moveTransition,flip,movespeed,offsetRotate,clippingList,swayReset,noDissolve,stopFrame] 
with open(work_json, encoding='utf-8') as infile:
    work_data = json.load(infile)
    
#[moveID,cameraPos,tiltPanRoll,zoom,focus]
with open(move_json, encoding='utf-8') as infile:
    move_data = json.load(infile)


#[frame,moveid,pos[x,y,z],roll[x,y,z],zoom,focus,objectlist,shootingtype,cameratype,movespeed,curve,offset]
cam_list=[]

for work_block in work_data["cameraWorkData"]:
    curve=[]
    for i in work_block["easing"]["m_Curve"]:
        curve.append([i["time"],i["value"],i["inSlope"],i["outSlope"]])
    offset=[work_block["offsetRotate"]["x"],work_block["offsetRotate"]["y"],work_block["offsetRotate"]["z"]]
    
    #id是fix的话就是定镜头，只在结尾有
    if (work_block["moveID"]=="Fix"):
        if (cam_end != "" ):
            print("more than one fix")
        else:
            cam_end=work_block["startFrame"]
            
    else:
        for move_block in move_data["cameraMoveData"]:
            if (work_block["moveID"] == move_block["moveID"]):
                pos=[]
                rot=[]
                for i in move_block["cameraPos"]:
                    pos.append([10*i["x"],10*i["y"],10*i["z"]])
                for i in move_block["tiltPanRoll"]:
                    rot.append([i["x"],i["y"],i["z"]])

                cam_list.append([work_block["startFrame"],move_block["moveID"],pos,rot,move_block["zoom"],move_block["focus"],work_block["objectList"],work_block["shootingType"],work_block["cameraType"],work_block["moveSpeed"],curve,offset])
                #print("frame:",work_block["startFrame"],"| id:",work_block["moveID"],"| pos:",len(pos),"| rot:",len(rot),"| zoom:",len(move_block["zoom"]),"| focus:",len(move_block["focus"]),"| list:",work_block["objectList"],"| shootingType:",work_block["shootingType"],"| cameraType:",work_block["cameraType"],"| moveSpeed:",work_block["moveSpeed"],"| Curve:",len(curve))     
                break
            else:
                continue
        
    

#[frame,pos,roll]
cam_len=cam_list[-1][0]
print(cam_len)
print(cam_end)


cam_data=[]
for i,cam_block in enumerate(cam_list):
    time=cam_block[0]
    #假设线性插值且镜头必定经过这些点
    
    start_frame=cam_block[0]

    if (cam_block[0]==cam_len):
        end_frame=cam_end-1
    else:
        end_frame=cam_list[i+1][0]-1
    

    frame_num=len(cam_block[2])
    if ( frame_num == 1 ):
        #start
        cam_data.append([
            cam_block[0],
            0.0,
            cam_block[2][0][0],cam_block[2][0][1],cam_block[2][0][2],
            cam_block[3][0][0],cam_block[3][0][1],cam_block[3][0][2],
            20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,
            int(cam_block[4][-1])
            ])

        #end
        cam_data.append([
            end_frame,
            0.0,
            cam_block[2][-1][0],cam_block[2][-1][1],cam_block[2][-1][2],
            cam_block[3][-1][0],cam_block[3][-1][1],cam_block[3][-1][2],
            20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,
            int(cam_block[4][0])
            ])
    else:
        #delta=(end_frame-start_frame)/(frame_num-1)
        delta=2        
        for j in range(0,frame_num-1):
            cam_data.append([
                int(cam_block[0])+int(j*delta),
                0.0,
                cam_block[2][j][0],cam_block[2][j][1],cam_block[2][j][2],
                cam_block[3][j][0],cam_block[3][j][1],cam_block[3][j][2],
                20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,
                int(cam_block[4][j])
                ])

        
        #end
        cam_data.append([
            end_frame,
            0.0,
            cam_block[2][-1][0],cam_block[2][-1][1],cam_block[2][-1][2],
            cam_block[3][-1][0],cam_block[3][-1][1],cam_block[3][-1][2],
            20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,20,107,
            int(cam_block[4][0])
            ])
    

#camera:list
'''
        [0]时间 int
        [1]距离 float
        [2:4]x,y,z 位置 float
        [5:7],x,y,z 欧拉角旋转 float
        [8:24]补间曲线 
        [8:11]"X移动"左下点x/y 右上点x/y int
        [12:15]"Y移动"左下点x/y 右上点x/y int
        [16:19]"Z移动"左下点x/y 右上点x/y int
        [20:23]"旋转"左下点x/y 右上点x/y int
        [24:27]"距离"左下点x/y 右上点x/y int
        [28:31]"FOV"左下点x/y 右上点x/y int
        [32]FOV int
'''

with open("./test.txt","w", encoding='utf-8') as test_file:
    for i in cam_data:
        test_file.write(",".join(map(str,i))+"\n")

        
data_to_vmd(cam=cam_data)
