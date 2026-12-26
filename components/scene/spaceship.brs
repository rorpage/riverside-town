' The silver spaceship that flies across the sky, much faster and less often
' than the airplane.
' These subs run in the scope of MainScene (see MainScene.xml), so they
' share m with MainScene.brs.

' Starts a flight, or waits again if the weather is bad for flying. The ship
' ends its flight a little higher or lower than it started.
sub onSpaceshipTimer()
    if not m.config.spaceship then return
    if m.precipKind <> "" or m.fog.visible or m.storm
        scheduleSpaceship()
        return
    end if
    m.spaceshipLeft = Rnd(2) = 2
    if m.spaceshipLeft
        fromX = 1930
        toX = -120
        speed = m.spaceshipSpeed + m.layerSpeeds.far
    else
        fromX = -120
        toX = 1930
        speed = m.spaceshipSpeed - m.layerSpeeds.far
    end if
    fromY = 225 + Rnd(50)
    toY = 225 + Rnd(50)
    m.spaceshipMove.keyValue = [[fromX, fromY], [toX, toY]]
    m.spaceshipAnim.duration = Abs(toX - fromX) / speed
    m.spaceship.translation = [fromX, fromY]
    updateSpaceshipImage()
    m.spaceship.visible = true
    m.spaceshipAnim.control = "start"
end sub

sub onSpaceshipState(event as object)
    if event.getData() <> "stopped" then return
    m.spaceship.visible = false
    scheduleSpaceship()
end sub

sub scheduleSpaceship()
    m.spaceshipTimer.duration = m.spaceshipWaitMin + Rnd(m.spaceshipWaitMore)
    m.spaceshipTimer.control = "start"
end sub

' Starts the wait for the first flight. It is also called after the network
' settings file turns the spaceship on or off. A ship in the air finishes its
' flight.
sub applySpaceship()
    if not m.config.spaceship
        m.spaceshipTimer.control = "stop"
    else if not m.spaceship.visible
        m.spaceshipTimer.duration = m.spaceshipFirstMin + Rnd(m.spaceshipFirstMore)
        m.spaceshipTimer.control = "start"
    end if
end sub

' Sets the image for the direction of the flight and the time of day
sub updateSpaceshipImage()
    suffix = ""
    if m.spaceshipLeft then suffix = "_left"
    m.spaceship.uri = "pkg:/images/spaceship" + suffix + "_" + m.period + ".png"
end sub
