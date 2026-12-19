"""Play a sequence of server runs with simulated players, time and interactions."""
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
harness = r'''
local now=0
local os={clock=function() return now end}
local task={spawn=function(fn) fn() end}
local function signal()
 return {Connect=function(self,fn) self.fire=fn end}
end
local function attributes()
 return {SetAttribute=function(self,k,v) self[k]=v end,GetAttribute=function(self,k) return self[k] end}
end
local workspace=attributes()
function workspace:GetServerTimeNow() return now+1000 end
local heartbeat={Heartbeat=signal(),IsStudio=function() return true end}
local crew={}
local players={PlayerAdded=signal(),PlayerRemoving=signal(),GetPlayers=function() return crew end}
-- All simulated players stand at the relay.
local position={Magnitude=0}
setmetatable(position,{__sub=function() return position end,__add=function() return position end})
local Vector3={new=function() return position end}
local CFrame={new=vector.create}
local Color3={fromRGB=vector.create}
local Random={new=function() return {NextInteger=function() return 1 end} end}
local Enum={PartType={},Material={}}
local Instance={new=function() return {Destroy=function(self) self.Parent=nil end} end}
local config=(function()
-- CONFIG
end)()
local game={GetService=function(_,name) return if name=="Players" then players else heartbeat end,
 ReplicatedStorage={Shared={SliceConfig=config},Remotes={WorldCue={FireClient=function() end,FireAllClients=function() end}}}}
local function require(v) return v end
local actions={}
local guards=0
local script={Parent={
 LastLamp=(function()
-- LAMP
 end)(),
 RequestGuard={alive=function(p) return p.Character,p.Character.Humanoid,p.Character.HumanoidRootPart end},
 InteractionService={bind=function(part,title,action,seconds,callback)
  local prompt={Enabled=true,fire=callback}
  actions[part.Name]=prompt
  return prompt
 end},
 EnemyService={start=function() end,setNight=function() end,clear=function() guards=0 end,
  count=function() return guards end,spawn=function(_,guard) if guard then guards+=1 end end},
 CombatService={start=function() end,equip=function() end},MovementService={teleport=function() end},
}}
local world=attributes()
local lamp={IsA=function() return true end,FindFirstChildOfClass=function() return nil end}
function world:FindFirstChild(name)
 if name=="ReturnLamp" then return lamp end
 return {Name=name,Position=position,IsA=function() return true end,GetDescendants=function() return {} end}
end
local service=(function()
-- RUN
end)()
local function join(name)
 local p=attributes()
 p.Name=name
 p.CharacterAdded=signal()
 function p:LoadCharacterAsync()
  self.Character={Humanoid={Died=signal()},HumanoidRootPart={Position=position},
   WaitForChild=function(self,k) return self[k] end}
  self.CharacterAdded.fire(self.Character)
 end
 table.insert(crew,p)
 players.PlayerAdded.fire(p)
 return p
end
local function step(dt)
 now+=dt
 heartbeat.Heartbeat.fire(dt)
end
local n=0
local function check(name,ok)
 assert(ok,name)
 n+=1
end
local function objective(words)
 check(words,string.find(workspace.Objective,words,1,true))
end
service.start(world)
local a=join("A")
local function reachIntake()
 objective("Restore")
 actions.Relay.fire(a)
 objective("Hold")
 step(config.RelaySeconds)
 objective("Open the intake")
 actions.Gate.fire(a)
 objective("3 left")
 guards=1
 step(0.25)
 objective("1 left")
 guards=0
 step(0.25)
 objective("Survive")
 actions.Extract.fire(a)
 check("day extraction refused",workspace.RunState=="Day")
 service.testPhase("Breaknight")
 objective("Recover the black box")
end
reachIntake()
actions.Extract.fire(a)
check("solo return",string.find(workspace.SignOff,"seat"))
check("safe lamp",lamp.Color==vector.create(94,221,202))
step(config.ResetSeconds)
check("new run",workspace.SignOff==nil and workspace.RunNumber==1 and actions.Gate.Enabled)
local b=join("B")
reachIntake()
b.Character.Humanoid.Died.fire()
check("deadline",b.EchoDeadline==workspace:GetServerTimeNow()+config.EchoLifetime)
actions.EchoTag.fire(a)
check("carrying",a.CarryingEcho=="B")
actions.Reboot.fire(a)
check("confirmed return",a.CarryingEcho=="" and b.EchoDeadline==nil)
actions.Extract.fire(a)
check("rescue sign-off",string.find(workspace.SignOff,"went back"))
step(config.ResetSeconds)
reachIntake()
b.Character.Humanoid.Died.fire()
actions.EchoTag.fire(a)
step(config.EchoLifetime+1)
check("expiry clears carrier",a.CarryingEcho=="" and b.EchoDeadline==nil)
service.testPhase("Breaknight")
actions.Extract.fire(a)
check("expired echo still missing",string.find(workspace.SignOff,"short 1"))
check("lamp left on",lamp.Color==vector.create(244,171,78))
step(config.ResetSeconds)
a.Character.Humanoid.Died.fire()
b.Character.Humanoid.Died.fire()
step(0.25)
check("wipe",workspace.RunState=="Reset" and workspace.SignOff==nil)
step(config.ResetSeconds)
reachIntake()
actions.Extract.fire(a)
check("clean team after wipe",string.find(workspace.SignOff,"chairs"))
print(n.." mission checks passed")
'''
for marker, path in [('CONFIG','shared/SliceConfig.lua'), ('LAMP','server/LastLamp.lua'),
                     ('RUN','server/RunService.lua')]:
    harness = harness.replace('-- '+marker, (root / 'src' / path).read_text())
with tempfile.TemporaryDirectory() as d:
    script = Path(d) / 'last_lamp.luau'
    script.write_text(harness)
    subprocess.run([sys.argv[1] if len(sys.argv)>1 else 'luau', str(script)], check=True)
