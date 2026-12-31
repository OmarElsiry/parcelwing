// Flight coordinates use pixels, measured to the right and down from the top left.
// With constant horizontal speed we can express altitude in terms of horizontal travel.
// A column supplies an upward acceleration across its width. Its integrated effect
// is quadratic inside the column and linear once the bird has flown through it.
liftCurve=function(x)
    if x<=0 then return 0
    if x>=88 then return x-44
    return x*x/176
end function
baseline=function(x)
    d=x-g.origin[0]
    y=g.origin[1]+0.00082*d*d
    for w in g.air
        a=g.origin[0]-w[0]+44
        y=y-w[1]*(liftCurve(a+d)-liftCurve(a)-d*limit(a/88))
    end for
    return y
end function
altitude=function(x)
    return baseline(x)+(x-g.origin[0])*g.slope
end function
// Store the zero-angle trajectory once per perch. Nudging the initial slope adds
// a linear offset. The preview and the collision tests use exactly the same curve.
pointAt=function(x)
    return [x,baseline(x),x-g.origin[0]]
end function
heightAt=function(p)
    return p[1]+p[2]*g.slope
end function
perchAt=function(index)
    g.stop=index
    g.origin=g.points[index]
    g.x=g.origin[0]
    g.y=g.origin[1]
    g.phase="aim"
    g.t=0
    g.down=0
    g.hand=0
    g.tilt=0
    g.trace=[]
    g.spent=[0]*3
    g.hold=0
    g.lock=0
    g.dots=[]
    g.checks=[]
    g.prizes=[]
    for x in range(g.x+26,1280,26)
        g.dots.push pointAt(x)
    end for
    for j in g.points.indexes
        a=g.points[j]
        if a[0]>g.x+64 then g.checks.push [pointAt(a[0]),a[1],j]
    end for
    for a in g.storms
        if a[0]+69<g.x then continue
        // The front edge matters on oblique approaches to a storm.
        for dx in [-60,-42,-22,0,22,42,60]
            if a[0]+dx>g.x then g.checks.push [pointAt(a[0]+dx),a[1],-1,51*sqrt(1-(dx/72)^2)]
        end for
    end for
    for j in g.stamps.indexes
        a=g.stamps[j]
        if a[0]>g.x then g.prizes.push [pointAt(a[0]),a[1],j]
    end for
    // Start the two introductory courses with a good line before the sweep moves.
    g.amp=0.9
    g.center=-0.21
    g.offset=0
    if g.i==0 then
        g.center=-0.821
        g.amp=0.032
    else if g.i==1 then
        g.center=[-0.64688,-0.19069][index]
        g.amp=0.49
    else
        g.amp=1.10
        g.offset=0.86*sin(g.i*3+index*7)
    end if
    g.aim=g.offset
    g.slope=g.center+g.amp*sin(g.aim)
end function
newRoute=function(i)
    g.i=i
    g.resume=i
    g.focus=i
    g.area=floor(i/4)
    g.data=routes[i]
    g.points=g.data[2]
    g.goal=g.data[3]
    g.stamps=g.data[4]
    g.storms=g.data[5]
    g.air=g.data[6]
    g.screen="play"
    g.score=0
    g.misses=0
    g.taken=[0,0,0]
    g.fx=[]
    g.notice=""
    g.popup=-9000
    g.k=0
    g.bonus=0
    g.jumps=0
    g.pick=0
    g.rise=-900
    g.launchCount=0
    g.guide=0
    perchAt 0
    print "!last,"+i
    print "!scene,"+g.area
end function
// Determine the first intersection to the right. No dependence on frame rate.
planArc=function
    g.target=-2
    g.endX=1320
    for check in g.checks
        p=check[0]
        if p[0]>=g.endX then continue
        j=check[2]
        radius=54
        if j==g.goal then radius=65
        if j<0 then radius=check[3]
        if abs(heightAt(p)-check[1])<=radius then
            g.target=j
            g.endX=p[0]
        end if
    end for
    for p in g.dots
        if p[0]>=g.endX then break
        y=heightAt(p)
        if y<40 or y>669 then
            g.target=-2
            g.endX=p[0]
            break
        end if
    end for
end function
burst=function(x,y,kind)
    if g.calm then return
    for i in range(0,8)
        a=i*2.4+g.k*3
        v=78+21*(i%4)
        g.fx.push [x,y,cos(a)*v,sin(a)*v-27,g.k,kind]
    end for
end function
takeoff=function
    if g.phase!="aim" then return
    planArc
    g.phase="fly"
    g.down=0
    g.t=0
    g.jumps=g.jumps+1
    g.launchCount=g.launchCount+1
    g.trace=[]
    g.tilt=0
    cue "takeoff"
    burst g.x-16,g.y,0
end function
notifyText=function(text)
    g.notice=text
    g.popup=g.k
end function
hit=function
    g.phase="miss"
    g.t=0
    g.misses=g.misses+1
    if g.target==-1 then
        notifyText "Storm ahead! Try another angle."
    else if g.y<100 then
        notifyText "Too high! Aim a little lower."
    else if g.y>565 then
        notifyText "Aim higher to stay above the water."
    else
        notifyText "Line up the dots with a hoop or mailbox."
    end if
    cue "miss"
    burst g.x,g.y,2
    // Only keep stamps from legs that ended at a safe stop.
    for i in g.spent.indexes
        if g.spent[i] then
            g.taken[i]=0
            g.score=g.score-1
        end if
    end for
end function
finish=function
    g.phase="delivered"
    g.t=0
    g.down=0
    g.bonus=(g.misses==0 and g.score==3)
    mark=1+g.score+g.bonus
    g.upgrade=mark>g.marks[g.i]
    g.marks[g.i]=high(mark,g.marks[g.i])
    print "!save,"+g.i+","+mark
    nextRoute=(g.i+1)%12
    if g.i==11 then
        for j in g.marks.indexes
            if g.marks[j]==0 then
                nextRoute=j
                break
            end if
        end for
    end if
    g.resume=nextRoute
    print "!last,"+nextRoute
    burst g.x,g.y,1
    cue "deliver"
end function
advance=function(ds)
    if g.screen!="play" then return
    g.k=g.k+ds
    g.t=g.t+ds
    if g.fx.len and g.k-g.fx[0][4]>0.88 then
        while g.fx.len
            if g.k-g.fx[0][4]<=0.88 then break
            g.fx.pull
        end while
    end if
    if g.phase=="aim" then
        if g.down then g.hold=g.hold+ds
        speed=1.23+0.06*g.area
        if g.i==0 then speed=1.02
        if g.gentle then speed=speed*0.52
        if g.down then speed=speed*0.19
        if g.hand==0 and (g.t>0.85 or g.i>1) then
            g.aim=g.aim+ds*speed
            g.slope=g.center+g.amp*sin(g.aim)
        end if
        planArc
    else if g.phase=="fly" then
        fromX=g.x
        speed=520
        if g.gentle then speed=395
        g.x=low(g.endX,fromX+ds*speed)
        g.y=altitude(g.x)
        g.tilt=limit((altitude(g.x+1)-g.y)*31,-34,40)
        if not g.calm then
            g.trace.push [g.x,g.y,g.k]
            if g.trace.len>22 then g.trace.pull
        end if
        for w in g.air
            if fromX<w[0] and g.x>=w[0] then
                cue "gust"
                g.rise=g.k
                burst w[0],g.y,0
            end if
        end for
        for p in g.prizes
            j=p[2]
            if g.taken[j] then continue
            if fromX<p[0][0] and g.x>=p[0][0] and abs(heightAt(p[0])-p[1])<=41 then
                g.taken[j]=1
                g.spent[j]=1
                g.score=g.score+1
                burst p[0][0],p[1],1
                cue "stamp",g.score
            end if
        end for
        if g.x>=g.endX then
            if g.target<0 then
                hit
            else
                g.landY=g.y
                g.phase="land"
                g.t=0
            end if
        end if
    else if g.phase=="land" then
        dest=g.points[g.target]
        g.y=g.landY+(dest[1]-g.landY)*limit(g.t/0.115)
        g.tilt=g.tilt*0.7
        if g.t>=0.115 then
            if g.target==g.goal then
                finish
            else
                cue "land"
                burst g.x,g.y,0
                perchAt g.target
                planArc
            end if
        end if
    else if g.phase=="miss" then
        if g.t>=0.42 then
            perchAt g.stop
            planArc
        end if
    else if g.phase=="delivered" then
        if g.t>0.78 then
            g.screen="receipt"
            g.t=0
            if g.bonus then cue "perfect"
        end if
    end if
end function
