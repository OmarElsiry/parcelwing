// The character and environment art are independent sprites. Airmail edges,
// postmarks, ticker, handoffs and the predicted arc are live MiniScript graphics.
motion=function
    if g.calm then return 0
    return now/1000
end function
swoosh=function(x,y,s,c)
    line x-s,y-0.51*s,x,y,2.74,c
    line x,y,x+s,y-0.55*s,2.74,c
end function
arrow=function(x,y,size,c)
    line x-size,y,x+size,y,5,c
    line x+0.12*size,y-size*0.87,x+size,y,5,c
    line x+0.12*size,y+size*0.87,x+size,y,5,c
end function
button=function(txt,x,y,w,h,main=0,sz=37)
    bg=shell
    fg=ink
    if main then
        bg=red
        fg=shell
    end if
    pill x,y+7,w,h,deep
    pill x,y,w,h,ink
    pill x,y,w-7,h-7,bg
    if main then
        label txt,x-14,y-1,sz,fg,1,0.3
        arrow x+w/2-48,y,13,fg
    else
        label txt,x,y-1,sz,fg,1,0.4
    end if
end function
badge=function(x,y,col=null)
    if col==null then col=shell
    disc x,y+4,34,deep
    disc x,y,34,ink
    disc x,y,31,col
end function
speaker=function
    x=1223
    y=55
    badge x,y
    rect x-17,y-6,11,13,ink
    for i in range(0,8)
        rect x-10+i,y-6-i,2,12+i*2,ink
    end for
    if g.muted then
        line x+3,y-6,x+15,y+6,4,red
        line x+3,y+6,x+15,y-6,4,red
    else
        for z in [6,12]
            a=x+z-2
            line a,y-z*0.88,a+4,y,3,ink
            line a+4,y,a,y+z*0.88,3,ink
        end for
    end if
end function
stripe=function(x,y,w)
    for i in range(0,floor((w-26)/48))
        line x+9+i*48,y+5,x+18+i*48,y-5,10,red
        line x+33+i*48,y+5,x+42+i*48,y-5,10,sea
    end for
end function
panel=function(x,y,w,h)
    l=x-w/2
    t=y-h/2
    rect l-3,t-3,w+6,h+14,deep
    rect l,t,w,h,paper
    stripe l+10,t+17,w-20
    stripe l+10,t+h-17,w-20
end function
tallies=function
    count=0
    stars=0
    medals=0
    for n in g.marks
        if n>0 then count=count+1
        if n==5 then medals=medals+1
        stars=stars+limit(n-1,0,3)
    end for
    return [count,stars,medals]
end function
flightBird=function(x,y,s,rot=0,tint=null)
    frame=floor(motion*11)%6
    draw "bird"+frame,x,y,s,rot,tint
end function
gleam=function(x,y,a,c)
    line x-a,y,x+a,y,2.5,c
    line x,y-a,x,y+a,2.5,c
    disc x,y,2.6,c
end function
postmark=function(x,y,s,c,bg)
    disc x,y,56*s,c
    disc x,y,52*s,bg
    disc x,y,47*s,c
    disc x,y,44*s,bg
    label "AIR",x,y-24*s,19*s,c,1,1.3
    label "MAIL",x,y+24*s,18*s,c,1,1.1
    rect x-42*s,y-s,84*s,2*s,c
    for n in [-1,0,1]
        for i in range(0,13)
            u=x+s*(53+6*i)
            a=y+s*18*n
            line u,a+sin(i*0.56)*5*s,u+6*s,a+sin((i+1)*0.56)*5*s,3*s,c
        end for
    end for
end function
titleArt=function
    t=motion
    draw "hero",640,360
    for i in range(0,16)
        u=i/16
        x=515+181*u
        y=424+20*sin(u*5.4)-89*u
        disc x,y+1,3.6,fade(shell,0.86)
        disc x,y,2.3,ink
    end for
    draw "letter",606,409+7*sin(t*2.8+1),0.59,-14+3*sin(t*3)
    draw "letter",652,345+9*sin(t*2.8),0.42,15-5*sin(t*3)
    bx=917+8*sin(t*1.5)
    by=273+13*sin(t*2.35)
    flightBird bx,by,1.10,-7+2*sin(t*2.35)
    gleam bx+150,by-106,9+2*sin(t*2.3),shell
    gleam bx+183,by-76,6,shell
    gleam bx-173,by-79,5,shell
    draw "wordmark",352,192,0.553,-1
end function
homePage=function
    titleArt
    totals=tallies
    label "THE SPARROW POST",331,85,25,ink,0,4
    line 134,85,166,85,3,ink
    line 494,85,526,85,3,ink
    txt="Start flying"
    if totals[0]>0 then txt="Continue"
    button txt,328,371,410,94,1,54
    button "Routes",248,478,254,71,0,36
    button "Help",466,478,135,71,0,34
    if totals[0]>0 then
        pill 330,569,388,53,ink
        draw "stamp",193,569,0.31,9
        label totals[1]+" / 36     "+totals[0]+" / 12 delivered",349,568,24,paper
    else
        pill 330,569,323,49,ink
        label "Tap or press SPACE",330,568,26,shell,0,0.6
    end if
    speaker
end function
bookPage=function
    draw "coast0",640,360
    rect 0,0,1280,720,[13,44,57,158]
    button "Back",110,55,155,60,0,32
    label "The route book",640,61,65,shell,1
    totals=tallies
    for j in range(0,11)
        x=226+276*(j%4)
        y=222+164*floor(j/4)
        mark=g.marks[j]
        col=[sea,ruby,ink][floor(j/4)]
        if j==g.focus then rect x-130,y-75,260,156,gold
        rect x-123,y-68,246,142,deep
        rect x-121,y-66,242,132,shell
        rect x-121,y-66,242,43,col
        label "ROUTE  "+pad(j+1),x,y-45,24,shell,0,1.6
        if mark then
            disc x+93,y-45,14,paper
            if mark==5 then disc x+93,y-45,14,gold
            line x+85,y-45,x+91,y-39,4,col
            line x+91,y-39,x+101,y-51,4,col
        end if
        label routes[j][0],x,y+1,30,ink,1
        for m in range(0,2)
            xx=x+(m-1)*42
            if mark>=m+2 then
                draw "stamp",xx,y+40,0.31,4*(m-1)
            else
                disc xx,y+40,7,tan
            end if
        end for
    end for
    label totals[0]+" / 12 delivered      "+totals[1]+" / 36 stamps      "+totals[2]+" / 12 gold seals",640,662,31,paper
    speaker
end function
helpPage=function
    draw "coast0",640,360
    rect 0,0,1280,720,[13,44,57,131]
    panel 640,360,982,639
    label "Flight school",640,126,62,ink,1
    draw "hoop",244,214,0.54
    draw "perch",245,209,0.165
    draw "box",244,309,0.43
    draw "stamp",244,400,0.55,-8
    draw "storm",244,489,0.35
    label "Aim the dotted trail",325,193,34,ink,1,0,1
    label "Hold to slow it. Drag up or down for fine control.",325,229,28,ink,0,0,1
    label "Release to fly",325,285,34,ink,1,0,1
    label "Land on gold hoops or fly straight to the red mailbox.",325,320,28,ink,0,0,1
    label "Collect three stamps",325,377,34,ink,1,0,1
    label "Deliver all three without a miss to earn a gold seal.",325,412,28,ink,0,0,1
    label "Read the weather",325,469,34,ink,1,0,1
    label "Blue currents lift you. Storm clouds send you back.",325,504,28,ink,0,0,1
    button "Got it",640,586,327,75,1,39
    label "SPACE to fly   /   H for help",346,573,21,sea
    label "UP / DOWN to aim",346,602,21,sea
    label "P pause   /   R retry   /   L routes",941,573,20,sea
    label "S gentle   /   M mute",941,602,21,sea
    speaker
end function
breeze=function(x,strength)
    length=65+strength*35
    rect x-44,108,88,472,[61,206,238,57]
    for side in [-1,1]
        xx=x+side*44
        for j in range(0,8)
            line xx,j*54+112,xx,j*54+131,2,[255,255,244,165]
        end for
    end for
    for j in range(0,4)
        yy=548-(motion*54+j*87)%411
        a=limit((yy-135)/70)*limit((552-yy)/76)
        c=fade(sea,a)
        if g.area==2 then c=fade(sky,a)
        line x-12,yy+9,x,yy-4,5,c
        line x,yy-4,x+12,yy+9,5,c
        line x,yy-4,x,yy+33,4,c
    end for
end function
deliveryBoard=function
    t=motion
    draw "coast"+g.area,640,360
    for wind in g.air
        breeze wind[0],wind[1]
    end for
    for j in range(0,2)
        xx=160+(t*21+145*j+71*g.area)%941
        yy=146+38*sin(j+1)+17*cos(t*0.8+j*7)
        swoosh xx,yy,7+3*sin(t*3.4+j),[255,254,227,138]
    end for
    // Mount the start and destination on striped dock posts.
    for j in [0,g.goal]
        item=g.points[j]
        x=item[0]
        y=item[1]+29
        rect x-11,y,22,720-y,ink
        rect x-8,y,16,720-y,paper
        for dy in range(0,720-y,43)
            line x-7,y+dy+20,x+7,y+dy+6,7,red
        end for
        pill x,y+21,94,16,ink
        pill x,y+19,90,10,tan
    end for
    draw "fg"+g.area,640+12*sin(t*0.54),595
    for j in g.points.indexes
        item=g.points[j]
        x=item[0]
        y=item[1]
        if g.phase=="aim" and g.target==j then
            rad=66+2.8*sin(t*5)
            disc x,y,rad+8,[255,255,238,95]
            disc x,y,rad,[255,255,219,150]
            gleam x+52,y-48,10,shell
        end if
        if j==g.goal then
            draw "box",x,y,0.7
            if g.phase=="aim" then
                yTip=y-88+4*sin(t*5)
                swoosh x,yTip,12,red
                swoosh x,yTip-9,12,red
            end if
        else if j>0 then
            if item[0]<g.origin[0] then
                draw "hoop",x,y,0.68,0,[255,255,255,95]
            else
                draw "hoop",x,y,0.70,2.4*sin(t*2+j)
            end if
        end if
    end for
    if g.phase=="aim" then
        c=ink
        if g.area==2 then c=paper
        if g.target==-1 then c=ruby
        for p in g.dots
            if p[0]>g.endX or p[2]<49 then continue
            y=heightAt(p)
            rad=4.3
            if g.target>=0 then rad=5.1
            disc p[0],y,rad+1.7,[255,253,224,192]
            disc p[0],y,rad,c
        end for
        if g.target>=0 then
            dest=g.points[g.target]
            xx=dest[0]+45
            yy=dest[1]+39
            disc xx,yy,19,shell
            disc xx,yy,16,sea
            line xx-9,yy,xx-3,yy+6,4,shell
            line xx-3,yy+6,xx+9,yy-7,4,shell
        end if
    end if
    for storm in g.storms
        draw "storm",storm[0],storm[1]+8+3*sin(t*2.3),0.62
    end for
    for j in g.stamps.indexes
        if g.taken[j] then continue
        a=g.stamps[j]
        yy=a[1]+3*sin(2.6*t+j*2.3)
        draw "stamp",a[0],yy,0.47,7*sin(2*t+j*3)
        gleam a[0]+23,yy-25,5+3*sin(5*t-j),shell
    end for
    for v in g.trace
        u=1-(g.k-v[2])/0.36
        if u>0 then disc v[0],v[1],u*7,fade(shell,u*0.89)
    end for
    if g.phase=="aim" then
        pose="perch"
        if now%3197<140 then pose="blink"
        draw pose,g.x,g.y+2*sin(t*4),0.308,2.6*sin(t*3.1)
    else if g.phase=="miss" then
        draw "blink",g.x,g.y+56*g.t,0.30+g.t*0.04,44*g.t,fade(white,1-g.t*2.4)
    else if g.phase=="delivered" then
        flightBird g.x-35+g.t*202,g.y-88-178*g.t,0.29,-14
        draw "letter",g.x,g.y-85*(1-limit(g.t/0.52)),0.64*(1-limit(g.t/0.52)),16
    else
        flightBird g.x,g.y,0.296,g.tilt
    end if
    for f in g.fx
        a=g.k-f[4]
        if a>0.72 then continue
        u=f[0]+a*f[2]
        v=f[1]+a*f[3]+154*a*a
        col=[shell,gold,red][f[5]]
        gleam u,v,7*(1-a/0.72),fade(col,1-a/0.72)
    end for
end function
instruments=function
    pill 201,58,365,68,ink
    pill 201,54,365,67,shell
    disc 59,54,26,red
    label pad(g.i+1),59,53,30,shell,1
    label g.data[0],229,53,35,ink,1
    pill 640,58,212,67,ink
    pill 640,54,212,67,shell
    for j in range(0,2)
        xx=640+(j-1)*63
        if g.taken[j] then
            draw "stamp",xx,54,0.42,(j-1)*6
        else
            draw "stamp",xx,54,0.41,0,[138,155,142,102]
        end if
    end for
    pill 968,58,215,66,ink
    col=shell
    state="Normal"
    if g.gentle then
        col=gold
        state="Gentle"
    end if
    pill 968,54,215,66,col
    label state,989,53,31,ink,1
    line 894,55,914,55,4,ink
    line 899,45,921,45,4,ink
    line 899,65,921,65,4,ink
    badge 1129,55
    rect 1118,43,8,25,ink
    rect 1132,43,8,25,ink
    speaker
    badge 58,655
    label "?",58,654,47,ink,1
    badge 1218,655
    for j in range(0,15)
        a=j*0.334-1.96
        b=a+0.334
        line 1218+15*cos(a),655+15*sin(a),1218+15*cos(b),655+15*sin(b),4,ink
    end for
    line 1212,639,1210,650,4,ink
    line 1212,639,1223,637,4,ink
    msg=""
    if g.phase=="aim" then
        msg="Hold to slow the dots. Release to fly."
        if g.i==0 then msg="Aim for the red mailbox. Tap or press SPACE to fly."
        if g.i==0 and g.target==g.goal then msg="On target! Tap or press SPACE to fly."
        if g.i==1 then msg="Catch a gold hoop to aim again."
        if g.i==2 then msg="Avoid storm clouds. Drag up or down to steer the dots."
        if g.i==3 then msg="Choose a hoop or skip it. Can you get every stamp?"
        if g.i==4 then msg="Blue currents lift you. Follow the bend in the trail."
        if g.i>=5 then msg="Fly to the mailbox for delivery. Stamps are a bonus."
        if g.target>=0 and g.i>0 then msg="On target! Tap or press SPACE to fly."
        if g.hand then msg="Drag or use UP / DOWN to adjust. Tap or press SPACE to fly."
        if g.down then msg="Release to fly. Drag up or down to adjust."
        if g.down and g.target>=0 then msg="On target! Release to fly."
        if g.k-g.popup<1.55 and not g.down then msg=g.notice
    else if g.phase=="miss" then
        msg=g.notice
    else if g.phase=="delivered" then
        msg="Special delivery!"
    end if
    if msg!="" then
        w=r.MeasureTextEx(body,msg,29,0).x+64
        pill 640,653,w,60,[10,39,56,236]
        label msg,640,651,29,shell
    end if
end function
pausePage=function
    rect 0,0,1280,720,[7,27,41,159]
    panel 640,360,628,638
    label "Taking a break",640,148,62,ink,1
    label pad(g.i+1)+"   /   "+g.data[0],640,201,28,sea
    button "Resume",640,282,411,84,1,42
    button "Start over",640,385,411,70,0,36
    button "Route book",640,480,411,70,0,36
    button "Flight school",640,577,411,70,0,36
    speaker
end function
receipt=function
    rect 0,0,1280,720,[7,27,41,151]
    panel 640,360,894,650
    label "ROUTE "+pad(g.i+1)+"    /    "+g.data[0].upper,640,109,26,sea,0,2
    title="Delivered!"
    if g.bonus then title="Special delivery!"
    label title,640,177,76,ink,1
    label g.data[1],640,248,30,ink
    for j in range(0,2)
        xx=640+(j-1)*116
        if g.taken[j] then
            draw "stamp",xx,334,0.76,8*(j-1)
        else
            draw "stamp",xx,334,0.72,0,[142,158,142,105]
        end if
    end for
    if g.bonus then
        postmark 882,337,0.87,red,paper
        label "3 / 3 stamps    +    Gold seal for a clean flight",640,419,28,ruby
    else
        missText=g.misses+" missed landings"
        if g.misses==1 then missText="1 missed landing"
        label g.score+" / 3 stamps     "+missText,640,419,28,sea
    end if
    next="Next route"
    if g.i==11 then next="View route book"
    button next,640,496,439,82,1,44
    button "Fly again",492,599,254,67,0,33
    button "Routes",786,599,254,67,0,33
    speaker
end function
paint=function
    if g.screen=="home" then
        homePage
    else if g.screen=="book" then
        bookPage
    else if g.screen=="help" then
        helpPage
    else
        deliveryBoard
        if g.screen=="pause" then
            pausePage
        else if g.screen=="receipt" then
            receipt
        else
            instruments
        end if
    end if
end function
