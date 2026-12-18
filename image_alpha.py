#处理含透明通道的贴图
import sys,os,cv2
input_file=sys.argv[1]
root,ext = os.path.splitext(input_file)
if ext==".png":
    image=cv2.imread(input_file, cv2.IMREAD_UNCHANGED)
    image[...,3] = 255
    cv2.imwrite(root+"_out.png", image)
