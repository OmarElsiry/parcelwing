# How to draw a flight path you can trust

![A sparrow on the first mail run](first.png)

The check mark on a gold hoop is a promise. Release the button now and the bird will reach it, even on a slow phone. Here is how Parcelwing keeps that promise with a little MiniScript.

## Start with horizontal distance

The sparrow always travels to the right at a constant horizontal speed. In screen coordinates, positive y points down. From a perch at `(x0,y0)`, use the distance `d = x - x0` to find the height.

```miniscript
height = function(x0, y0, slope, x)
    d = x - x0
    return y0 + slope*d + 0.00082*d*d
end function
print height(146, 428, -0.821, 1125)
```

That prints about 410, the height of the first mailbox. The negative slope lifts the sparrow at launch. The squared term bends the flight back toward the water. Plot that function every 26 pixels to get the preview. A frame of animation increases x by speed times elapsed seconds and asks the same function where to draw the bird.

Try changing the slope to -0.7. The mailbox is 979 pixels away, so a change of 0.121 moves the endpoint down by about 118 pixels. That is why the game offers a slow sweep and fine adjustment.

## Add an updraft without a jump

![An afternoon flight across two updrafts](canal.png)

A blue column is 88 pixels wide. If we simply subtract a constant height as the bird enters the column, it jumps. If we change the slope all at once, the path has a sharp corner. Instead, change the slope gradually across the column and keep the new slope on exit.

```miniscript
liftCurve = function(x)
    if x <= 0 then return 0
    if x >= 88 then return x - 44
    return x*x/176
end function
```

Here x is measured from the left edge of the column. At the exit, both formulas give 44 and both slopes equal 1. Multiply the result by the strength and subtract it from the flight height.

A hoop can sit inside a column. On takeoff, subtract the height and slope already accumulated before that hoop so the new flight starts exactly at the perch. See `baseline` in [flight.ms](../src/flight.ms) for the complete formula.

## Check what the bird crosses

A short frame can end just before a stamp, and a long one can end far beyond it. Testing only the last visible position loses stamps. Instead, keep the previous x and ask whether the flight crossed the stamp's x during this frame.

```miniscript
if oldX < stampX and newX >= stampX then
    if abs(altitude(stampX)-stampY) <= 41 then collectStamp
end if
```

This last snippet uses the game's altitude function and a placeholder collection handler. The real code also remembers which stamps were picked up on this leg, so a miss only drops those.

For each possible landing point, Parcelwing caches the zero-slope height and its distance from the current perch. A new slope only needs a multiply and an add per point. Seven samples approximate each storm's oval. The earliest intersection wins. The preview shows the selected hoop, and the launch reuses that calculation.

## Change a course

In [routes.ms](../src/routes.ms) each entry holds a name, a note, a list of landing points, the mailbox index, three stamp coordinates, clouds and wind columns. The first point is the start. Extra hoops can be listed after the mailbox.

Try moving the middle stamp of the first route from `[636,221]` to `[636,185]` and rebuild. The mailbox stays where it was, but the edge of the collection window now matters. Move it back when you are done.
