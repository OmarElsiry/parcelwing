// Input is buffered, so a full tap between frames is still seen exactly once.
// 20 = touch down, 21 = release, 22 = drag. Space/Enter use 1 and 0.
pauseGame=function
    g.down=0
    if g.screen=="play" and g.phase!="delivered" then
        g.screen="pause"
        print "!scene,-1"
    end if
end function
resumeGame=function
    g.screen="play"
    print "!scene,"+g.area
    cue "select"
end function
openBook=function
    g.down=0
    g.screen="book"
    g.focus=g.resume
    print "!scene,0"
    cue "page"
end function
home=function
    g.screen="home"
    g.down=0
    print "!scene,0"
    cue "page"
end function
openHelp=function
    g.down=0
    g.helpBack=g.screen
    g.screen="help"
    cue "page"
end function
beginRoute=function(i)
    newRoute i
    planArc
    cue "select"
end function
respond=function(key,x,y,stamp)
    if key==-1 then
        pauseGame
        return
    end if
    if key==-2 then
        g.down=0
        return
    end if
    if key==4 then
        soundToggle
        return
    end if
    if key==11 then
        slowToggle
        return
    end if
    if key==22 then
        if not g.down or g.screen!="play" or g.phase!="aim" then return
        dy=y-g.startY
        if abs(dy)>6 or g.hand==2 then
            g.hand=2
            g.slope=limit(g.s0+dy*0.0044,-1.53,1.01)
            planArc
        end if
        return
    end if
    if key==21 or key==0 then
        if g.down and g.screen=="play" and g.phase=="aim" then takeoff
        g.down=0
        return
    end if
    tap=key==20
    if tap and near(x,y,1223,55,92,92) then
        soundToggle
        return
    end if
    if g.screen=="home" then
        if key==1 or (tap and near(x,y,328,371,422,104)) then
            beginRoute g.resume
        else if key==5 or (tap and near(x,y,248,478,264,79)) then
            openBook
        else if key==6 or (tap and near(x,y,466,478,142,79)) then
            openHelp
        end if
        return
    end if
    if g.screen=="help" then
        if key==1 or key==2 or key==6 or (tap and near(x,y,640,586,346,94)) then
            g.screen=g.helpBack
            if g.screen=="play" then print "!scene,"+g.area
            cue "page"
        end if
        return
    end if
    if g.screen=="book" then
        if key==2 or (tap and near(x,y,110,56,176,77)) then
            home
        else if key==1 then
            beginRoute g.focus
        else if key>=7 and key<=10 then
            g.focus=(g.focus+[8,4,11,1][key-7])%12
            cue "select"
        else if tap then
            for j in range(0,11)
                xx=226+276*(j%4)
                yy=222+164*floor(j/4)
                if near(x,y,xx,yy,254,145) then
                    beginRoute j
                    return
                end if
            end for
        end if
        return
    end if
    if key==5 then
        openBook
        return
    end if
    if key==3 then
        beginRoute g.i
        return
    end if
    if g.screen=="receipt" then
        if key==1 or (tap and near(x,y,640,496,466,100)) then
            if g.i==11 then
                openBook
            else
                beginRoute g.i+1
            end if
        else if tap and near(x,y,492,602,275,72) then
            beginRoute g.i
        else if tap and near(x,y,786,602,272,72) then
            openBook
        end if
        return
    end if
    if g.screen=="pause" then
        if key==1 or key==2 or (tap and near(x,y,640,282,422,96)) then
            resumeGame
        else if tap and near(x,y,640,385,422,80) then
            beginRoute g.i
        else if tap and near(x,y,640,480,422,80) then
            openBook
        else if key==6 or (tap and near(x,y,640,577,422,77)) then
            openHelp
        end if
        return
    end if
    if key==2 or (tap and near(x,y,1129,55,85,90)) then
        pauseGame
        return
    end if
    if key==6 or (tap and near(x,y,58,655,91,91)) then
        openHelp
        return
    end if
    if tap and near(x,y,968,55,214,82) then
        slowToggle
        return
    end if
    if tap and near(x,y,1218,655,98,91) then
        beginRoute g.i
        return
    end if
    if g.phase!="aim" then return
    if key==7 or key==8 then
        g.hand=1
        g.slope=limit(g.slope+0.027*(2*key-15),-1.53,1.01)
        planArc
    else if tap or key==1 then
        g.down=1
        g.s0=g.slope
        g.startY=y
        g.hold=0
        if g.hand==2 then g.hand=1
    end if
end function

layer=new Display
layer.mode=10
layer.render=@paint
layer.install 0
frames=0
while true
    print "!poll"
    rows=file.readLines("assets/flight.txt")
    header=rows[0].split(",")
    previous=now
    now=header[0].val
    dt=limit((now-previous)/1000,0,0.12)
    if frames==0 then
        g.muted=header[1].val
        g.gentle=header[2].val
        g.calm=header[3].val
        g.i=header[4].val
        g.resume=g.i
        for n in g.marks.indexes
            g.marks[n]=header[5+n].val
        end for
        print "!scene,0"
    end if
    if now-previous>1600 and previous>0 then pauseGame
    for row in rows[1:]
        if not row then continue
        parts=row.split(",")
        respond parts[0].val,parts[1].val,parts[2].val,parts[3].val
    end for
    advance dt
    // TEST FRAME
    frames=frames+1
    if frames==2 then print "FRAME_READY"
    yield
end while
