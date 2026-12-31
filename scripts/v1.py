import pikepdf,sys,subprocess,glob,cv2,time
P=sys.argv[1];t=time.time();src=pikepdf.open(P);o=pikepdf.new();n=[]
for i in range(8,600,2):
    for k,im in src.pages[i].images.items():
        if '/SMask' in im:
            m=o.copy_foreign(im['/SMask']);w,h=int(m.Width),int(m.Height)
            pg=o.add_blank_page(page_size=(w,h));pg.Resources=pikepdf.Dictionary(XObject=pikepdf.Dictionary(I=m));pg.Contents=o.make_stream(f'q {w} 0 0 {h} 0 0 cm /I Do Q'.encode());n.append(i+1);break
o.save('t1/m.pdf');print(len(n),time.time()-t)
subprocess.run(['pdfimages','-png','t1/m.pdf','t1/m'],check=True)
for f,i in zip(sorted(glob.glob('t1/m-*.png')),n):
    m=cv2.imread(f,0)
    if m.shape[0]<3000:continue
    m=m if m.mean()>128 else 255-m
    cv2.imwrite(f'p1/v1-{i:03d}.png',cv2.GaussianBlur(m,(0,0),.8))
print(len(glob.glob('p1/*')),time.time()-t)
