import os,sys, numpy as np, mediapipe as mp
from PIL import Image
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as v
D=v.FaceLandmarker.create_from_options(v.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_buffer=open('face.task','rb').read()),output_facial_transformation_matrixes=True,num_faces=1))
def puntos(im):
    im=im.convert('RGB'); r=D.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(np.array(im)))); w,h=im.size
    if not r.face_landmarks: return None,None
    return np.array([[p.x*w,p.y*h,p.z*w] for p in r.face_landmarks[0]]), np.array(r.facial_transformation_matrixes[0])
if __name__=='__main__':
    for f in sys.argv[1:]:
        im=Image.open(f); p,M=puntos(im); n=f.replace('\\','/').split('/')[-1].split('.')[0]; np.save(n+'.npy',p); R=M[:3,:3]
        print(n,im.size,'rot',np.degrees([np.arctan2(-R[2,0],R[0,0]),np.arcsin(R[2,1]),np.arctan2(R[1,0],R[1,1])]).round(1),'cara',p[:,:2].min(0).round(),p[:,:2].max(0).round())
