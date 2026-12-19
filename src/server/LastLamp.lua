--!strict
-- Keep the objective and closing exchange consistent with the server's run.
local LastLamp = {}

function LastLamp.objective(phase: string, active: boolean, restored: boolean, open: boolean, guards: number): string
 if phase == "Complete" then return "Record recovered" end
 if phase == "Reset" then return "Signal lost" end
 if not restored then
  return if active then "Hold the relay perimeter" else "Restore the western manual relay"
 end
 if not open then return "Open the intake gate" end
 if guards > 0 then return "Clear the intake guards  ·  " .. guards .. " left" end
 if phase == "Breaknight" then return "Recover the black box at the back of the intake" end
 return "Survive until Breaknight to unlock the black box"
end

function LastLamp.signOff(missing: number, rescues: number, crewSize: number): string
 if missing > 0 then
  return "MARA  /  We're short " .. missing .. ". Leave the lamp on."
 elseif rescues > 0 then
  return "MARA  /  All here. Good thing we went back."
 elseif crewSize == 1 then
  return "MARA  /  There you are. I kept a seat for you."
 end
 return "MARA  /  Everyone's back. Ivo, go count the chairs again."
end

return table.freeze(LastLamp)
