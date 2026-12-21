-- mGBA script: receive player 2's buttons over TCP and hand them to the co-op ROM every frame.
-- Load from Tools > Scripting in mGBA (Qt), File > Load script. Sender: tools/p2_keys.py (Windows) or tools/p2_pad.py
-- (macOS, Linux, Windows) on the same computer.
-- Wire format: 2 bytes little-endian, bits 0-9 = GBA keys active-high (A B Sel Start R L U D R L).

local PORT = 7777
-- Who may connect: only this computer (a friend over Parsec plays through the host's controller, so this is enough).
-- Set to "0.0.0.0" only to send keys from another computer on the network (p2_keys.py --host <this PC>).
local LISTEN = "127.0.0.1"
local REMOTE_ADDR = nil   -- filled in from build/coop.sym (g_p2_remote) below, or set by hand
local VALID = 0x8000

-- Try to read the address from the symbol file next to the ROM, else fall back to g_p2_remote's
-- pinned address 0x0203FF00 (docs/ids.md "Memory"; tools/mgba/netplay.lua uses the same).
local function readSymbol()
  local f = io.open("coop.sym", "r")
  if not f then return nil end
  for line in f:lines() do
    local addr = line:match("^(%x+) %a g_p2_remote")
    if addr then f:close(); return tonumber(addr, 16) end
  end
  f:close()
  return nil
end
REMOTE_ADDR = REMOTE_ADDR or readSymbol() or 0x0203FF00

local latest = 0
local connected = false
-- Only one copy may run: macOS refuses the port to a second one, but Windows shares it, and the idle copy would then
-- clear player 2's buttons every frame. File > Reset clears _G, so the script loads again after it.
local server = not _G.p2_input_loaded and socket.bind(LISTEN, PORT) or nil
if not server then
  console:error("p2_input: already loaded, or port " .. PORT .. " is busy. In this window choose File > Reset, then load it again.")
  return
end
_G.p2_input_loaded = true
local client = nil

-- The helpers send at least 20 times a second, so silence means the helper is gone. mGBA does not always report a
-- closed connection (seen on macOS), so after SILENT frames and SILENT_SECS seconds without data we drop it ourselves.
-- Both must pass: frames alone would trip in fast-forward, seconds alone after a pause.
local SILENT, SILENT_SECS = 180, 3
local quiet, lastData = 0, os.time()

local function drain()
  -- read everything queued; the newest complete word wins
  local guard = 0
  while client and client:hasdata() and guard < 64 do
    local data = client:receive(256)
    if not data or #data == 0 then break end
    quiet, lastData = 0, os.time()
    if #data >= 2 then
      local b1, b2 = data:byte(#data - 1, #data)
      latest = b1 + b2 * 256
    end
    guard = guard + 1
  end
end

local function onData() drain() end

local function drop()
  local c = client
  client = nil
  connected = false
  latest = 0
  if c then
    c:close()
    console:log("p2_input: sender disconnected")
  end
end

local function onAccept()
  local c = server:accept()
  if not c then return end
  if client then client:close() end
  client = c
  connected = true
  latest = 0
  quiet, lastData = 0, os.time()
  client:add("received", onData)
  client:add("error", function() if client == c then drop() end end)
  console:log("p2_input: sender connected")
end

server:add("received", onAccept)
server:listen(1)
console:log(string.format("p2_input: listening on %d, writing to %08X", PORT, REMOTE_ADDR))

callbacks:add("frame", function()
  server:poll()
  if client then client:poll(); drain() end
  if client then
    quiet = quiet + 1
    if quiet > SILENT and os.time() - lastData >= SILENT_SECS then drop() end
  end
  if emu then
    if connected then emu:write16(REMOTE_ADDR, (latest & 0x3FF) | VALID)
    else emu:write16(REMOTE_ADDR, 0) end
  end
end)
