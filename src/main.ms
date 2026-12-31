// Parcelwing • a little post office over the Mediterranean
// This file sets up Soda, the drawing vocabulary and shared state.
// The bundler appends routes, flight, paint and loop, in that order.
r=raylib
r.SetTraceLogLevel r.LOG_WARNING
if not r.IsWindowReady then r.InitWindow 1280,720
if r.GetScreenWidth!=1280 then r.SetWindowSize 1280,720
r.SetExitKey 0
import "soda"
for n in range(0,6)
    display(n).mode=displayMode.off
end for
display(7).color="#163447"
heading=r.LoadFontEx("assets/Lilita.ttf",90)
body=r.LoadFontEx("assets/Nunito.ttf",56)
if r.hasIndex("SetTextureFilter") then
    r.SetTextureFilter heading.texture,1
    r.SetTextureFilter body.texture,1
end if
white=[255,255,255,255]
ink=[21,52,71,255]
deep=[13,41,56,255]
cyan=[75,200,197,255]
red=[210,65,46,255]
ruby=[155,43,35,255]
sky=[174,227,227,255]
gold=[255,193,66,255]
light=[255,233,162,255]
shell=[255,246,219,255]
paper=[255,241,209,255]
tan=[220,188,143,255]
mist=[103,123,120,255]
sea=[15,110,119,255]
art={}
for id in ["coast0","coast1","coast2","fg0","fg1","fg2","hero","bird0","bird1","bird2","bird3","bird4","bird5","perch","blink","letter","stamp","hoop","box","storm","wordmark"]
    sp=new Sprite
    sp.image=file.loadImage("assets/"+id+".png")
    if r.hasIndex("SetTextureFilter") then r.SetTextureFilter sp.image.texture,1
    art[id]=sp
end for
low=function(a,b)
    if a<b then return a
    return b
end function
high=function(a,b)
    if a>b then return a
    return b
end function
limit=function(z,l=0,u=1)
    return low(u,high(l,z))
end function
fade=function(c,t)
    return [c[0],c[1],c[2],round(limit(t)*255)]
end function
draw=function(id,x,y,s=1,angle=0,tint=null)
    sp=art[id]
    sp.x=x
    sp.y=720-y
    sp.scale=s
    sp.rotation=-angle
    if tint==null then sp.tint=white else sp.tint=tint
    sp.draw
end function
label=function(txt,x,y,sz,c=null,bold=0,space=0,align=0)
    if c==null then c=ink
    ft=body
    if bold then ft=heading
    szTxt=r.MeasureTextEx(ft,txt,sz,space)
    r.DrawTextEx ft,txt,[round(x-(1-align)*szTxt.x/2),round(y-sz/2)],sz,space,c
end function
rect=function(x,y,w,h,c)
    r.DrawRectangle round(x),round(y),round(w),round(h),c
end function
disc=function(x,y,rad,c)
    r.DrawCircle round(x),round(y),rad,c
end function
line=function(x,y,xx,yy,th,c)
    r.DrawLineEx [x,y],[xx,yy],th,c
end function
pill=function(x,y,w,h,c)
    rad=h/2
    rect x-w/2+rad,y-rad,w-h,h,c
    disc x-w/2+rad,y,rad,c
    disc x+w/2-rad,y,rad,c
end function
pad=function(n)
    if n<10 then return "0"+n
    return ""+n
end function
sq=function(v)
    return v*v
end function
near=function(x,y,u,v,w,h)
    return abs(x-u)<=w/2 and abs(y-v)<=h/2
end function
g={"screen":"home","back":"home","phase":"aim","i":0,"area":0,"focus":0,"gentle":0,"muted":0,"calm":0}
g.marks=[0]*12
g.slope=0
g.score=0
g.misses=0
g.stop=0
g.t=0
g.k=0
g.down=0
g.aim=0
g.x=0
g.y=0
g.fx=[]
g.trace=[]
g.lock=0
g.hand=0
g.helpBack="home"
g.bonus=0
g.notice=""
g.popup=-9000
now=0
dt=0
cue=function(name,num=0)
    if not g.muted then print "!cue,"+name+","+num
end function
soundToggle=function
    g.muted=1-g.muted
    print "!mute,"+g.muted
    cue "select"
end function
slowToggle=function
    g.gentle=1-g.gentle
    print "!gentle,"+g.gentle
    cue "select"
end function
