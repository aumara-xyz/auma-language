"""Rigged right hand (WebXR generic hand, MIT) with simple finger controls."""
import json,struct,numpy as np
GLB=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'generic-hand-right.glb')
def quat(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def rot(axis,a):
    axis=np.asarray(axis,float);axis=axis/np.linalg.norm(axis);a=np.radians(a)
    K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
    return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
b=open(GLB,'rb').read();l=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+l]);B=b[20+l+8:]
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']]
    t={5126:'<f4',5121:'u1',5123:'<u2'}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    o=v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(B,t,a['count']*n,o).reshape(a['count'],n)
V=acc(0).astype(float);Jt=acc(3).astype(int);W=acc(4).astype(float);W/=W.sum(1,keepdims=True);F=acc(5).reshape(-1,3).astype(int)
JP=np.array([J['nodes'][i]['translation'] for i in range(25)],float)
NAMES=[J['nodes'][i]['name'] for i in range(25)]
if __name__=='__main__':
    print(V.min(0),V.max(0)); 
    for n,p in zip(NAMES,JP): print(n,p.round(3))
