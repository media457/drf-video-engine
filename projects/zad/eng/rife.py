# RIFE v4.6 (rife-ncnn-vulkan, CPU via lavapipe) frame interpolation: fdel approved 19:40. frames -> N evenly spaced frames
import subprocess,os,shutil,glob,tempfile
BIN='/home/user/rife/x/rife-ncnn-vulkan-20221029-ubuntu'
def rife_dir(src_dir,out_dir,n):
    os.makedirs(out_dir,exist_ok=True)
    subprocess.run([BIN+'/rife-ncnn-vulkan','-i',src_dir,'-o',out_dir,'-m',BIN+'/rife-v4.6','-n',str(n),'-j','2:4:2'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def rife_retime(pre,vf,n_mult_or_count,fps_out,out,count=False):
    td=tempfile.mkdtemp(dir='/home/user/zad/tmp_rife')
    si=td+'/in'; so=td+'/out'; os.makedirs(si)
    subprocess.run(pre+['-vf',vf,si+'/%05d.png'],check=True)
    nin=len(os.listdir(si)); n=int(n_mult_or_count) if count else int(nin*n_mult_or_count)
    rife_dir(si,so,n)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-framerate',str(fps_out),'-i',so+'/%08d.png','-c:v','libx264','-preset','fast','-crf','11','-pix_fmt','yuv420p',out],check=True)
    shutil.rmtree(td)
