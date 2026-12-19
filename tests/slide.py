"""Exercise movement inputs and server transitions using controlled physics samples."""
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
harness = r'''
local now = 0
local os = {clock=function() return now end}
local function signal()
 return {Connect=function(self,fn) self.fire=fn; return {Disconnect=function() end} end}
end
local heartbeat=signal()
local remote=signal()
local players={PlayerAdded=signal(),PlayerRemoving=signal(),GetPlayers=function() return {} end}
local vectorMeta={}
local function vec(x,y,z) return setmetatable({X=x,Y=y,Z=z},vectorMeta) end
function vectorMeta.__index(v,k)
 if k=="Magnitude" then return math.sqrt(v.X^2+v.Y^2+v.Z^2) end
 if k=="Unit" then return v*(1/v.Magnitude) end
 if k=="Dot" then return function(a,b) return a.X*b.X+a.Y*b.Y+a.Z*b.Z end end
end
function vectorMeta.__mul(a,b) return vec(a.X*b,a.Y*b,a.Z*b) end
function vectorMeta.__sub(a,b) return vec(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end
local Vector3={new=vec,zero=vec(0,0,0)}
local game={
 GetService=function(_,name) return if name=="Players" then players else {Heartbeat=heartbeat} end,
 ReplicatedStorage={
  Shared={MovementConfig=(function()
-- CONFIG
  end)(),MovementMath=(function()
-- MATH
  end)()},
  Remotes={MovementIntent={OnServerEvent=remote}, MovementSnapshot={FireClient=function() end}}
 }
}
local function require(x) return x end
local onGround=true
local body={
 setLow=function() end,
 ground=function() return if onGround then {Normal=vec(0,1,0)} else nil end,
 canStand=function() return true end,
}
local script={Parent={CharacterBody={configureGroups=function() end,new=function() return body end}}}
local Enum={ActuatorRelativeTo={},VelocityConstraintMode={},ForceLimitMode={},OrientationAlignmentMode={},
 HumanoidStateType={Physics=1,Running=2,Swimming=3,Climbing=4,Jumping=5}}
local Instance={new=function() return {} end}
local Vector2={new=function(x,y) return vec(x,y,0) end}
local CFrame={lookAt=function() return {} end}
local workspace={Gravity=196,Blockcast=function() return nil end}
local service=(function()
-- SERVICE
end)()
service.start()
local function spawn()
 local player={CharacterAdded=signal(),CharacterRemoving=signal()}
 players.PlayerAdded.fire(player)
 local h={Health=100,Died=signal(),GetState=function() return 2 end,
  ChangeState=function() end,SetStateEnabled=function() end}
 local root={Parent=true,Position=Vector3.zero,AssemblyMass=1,AssemblyLinearVelocity=Vector3.zero}
 local c={Parent=true,Humanoid=h,HumanoidRootPart=root,WaitForChild=function(self,key) return self[key] end,
  SetAttribute=function(self,k,v) self[k]=v end,GetAttribute=function(self,k) return self[k] end}
 player.Character=c
 player.CharacterAdded.fire(c)
 local function intent(enabled,moving) remote.fire(player,c,"Intent",{sprint=enabled,moving=moving}) end
 local function press() remote.fire(player,c,"CrouchSlide") end
 return c,intent,press
end
local function step(c,speed,elapsed)
 now+=elapsed
 c.HumanoidRootPart.AssemblyLinearVelocity=vec(speed,0,0)
 heartbeat.fire(elapsed)
end
local n=0
local function check(name,actual,expected)
 assert(actual==expected,name.." got "..tostring(actual))
 n+=1
end
local c,intent,press=spawn()
intent(true,true)
press()
check("same-frame shift+C",c.MovementState,"Walk")
step(c,16,0.03)
check("accelerating",c.MovementState,"Sprint")
step(c,21,0.05)
check("buffered slide",c.MovementState,"Slide")
check("single stamina charge",math.floor(c.Stamina),87)
step(c,21,0.05)
check("no second charge",math.floor(c.Stamina),87)
onGround=false
step(c,21,0.05)
check("leaving ground ends slide",c.MovementState,"Sprint")
onGround=true
press()
step(c,21,0.03)
check("cooldown keeps sprint",c.MovementState,"Sprint")
c,intent,press=spawn()
intent(false,true)
press()
check("ordinary crouch",c.MovementState,"Crouch")
step(c,0,0.15)
press()
check("stand",c.MovementState,"Walk")
c,intent,press=spawn()
intent(true,true)
press()
step(c,15,0.12)
step(c,22,0.12)
check("expired input",c.MovementState,"Sprint")
c,intent,press=spawn()
intent(true,true)
press()
intent(false,true)
step(c,22,0.02)
check("released sprint cancels",c.MovementState,"Walk")
intent(true,true)
step(c,22,0.15)
check("cancelled press stays cancelled",c.MovementState,"Sprint")
onGround=false
press()
onGround=true
step(c,22,0.02)
check("air press cannot slide on landing",c.MovementState,"Sprint")
press()
step(c,22,0.15)
press()
step(c,22,0.02)
check("established sprint slides",c.MovementState,"Slide")
print(n.." slide checks passed")
'''
for marker, path in [('CONFIG','shared/MovementConfig.lua'), ('MATH','shared/MovementMath.lua'),
                     ('SERVICE','server/MovementService.lua')]:
    harness = harness.replace('-- '+marker, (root / 'src' / path).read_text())
with tempfile.TemporaryDirectory() as d:
    script = Path(d) / 'slide.luau'
    script.write_text(harness)
    subprocess.run([sys.argv[1] if len(sys.argv)>1 else 'luau', str(script)], check=True)
