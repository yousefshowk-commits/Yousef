from shots2 import *
from shots3 import *
from shots4 import *
import shots
def frame(n):
    t=n/30+1e-6
    if t<5.30:return shots.frame(n)
    if t<6.80:
        im=shot4(t,n)
        if t>6.42:im=shot5_front(im,t)
        if t<5.68:   # the white panel of the sign becomes the paper
            im=page_drop(im,t);o=1-ease(seg(t,5.40,5.47))
            if o>0:
                sg=shots.shot3(t,n);z=1+in3(seg(t,5.28,5.47))*9;M=shots.signmat(t);c=M[:,:2]@np.float32([1655,205])+M[:,2];e=ease(seg(t,5.29,5.44))
                im=im*(1-o)+cv2.warpAffine(sg,mat(lerp(c[0],540,e),lerp(c[1],960,e),z,c[0],c[1]),(W,H),borderMode=cv2.BORDER_REPLICATE)*o
    elif t<7.95:im=shot5(t,n)
    elif t<9.42:im=shot6(t,n)
    elif t<10.65:
        im=shot7(t,n);p=seg(t,9.42,9.80)
        if p<1:im=boxes(im,t,ease(p)**1.3)
        im=storm(im,t,10.42,10.68,10.98)
    elif t<14.05:
        im=storm(shot89(t,n),t,10.42,10.66,10.96)
    elif t<15.75:
        im=shot10(t,n)
        if t<14.35:im=flycloth(im,t)
    elif t<17.58:
        im=shot11(t,n)
        if t>17.40:o=ease(seg(t,17.40,17.58));im=im*(1-o)+shot12(t,n)*o
    elif t<19.25:im=shot12(t,n)
    elif t<20.80:im=shot13(t,n)
    elif t<22.0:
        im=shot14(t,n)
        if t<21.13:im=tear(im,t)
    elif t<23.98:im=shot15(t,n)
    elif t<25.40:im=shot16(t,n)
    elif t<26.66:im=shot17(t,n)
    elif t<28.76:im=shot18(t,n)
    elif t<30.35:im=shot19(t,n)
    elif t<30.80:return np.zeros((H,W,3),np.uint8)
    else:im=shot20(t,n)
    return finish(im,n)
