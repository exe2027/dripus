import bpy
try:
    bpy.ops.preferences.addon_enable(module="blender_mcp_addon")
except Exception as e:
    print("WARN enable addon:", e, flush=True)
try:
    bpy.context.preferences.system.use_online_access = True
except Exception:
    pass
try:
    bpy.ops.wm.save_userpref()
except Exception:
    pass

def _start_mcp():
    try:
        scene = bpy.context.scene
        if hasattr(scene, "blendermcp_port"):
            scene.blendermcp_port = 9876
        if hasattr(bpy.ops, "blendermcp") and hasattr(bpy.ops.blendermcp, "start_server"):
            bpy.ops.blendermcp.start_server()
            print("DRIPUS_MCP_STARTED 127.0.0.1:9876", flush=True)
        else:
            print("OPS_MCP:", [x for x in dir(bpy.ops) if "mcp" in x.lower() or "blender" in x.lower()], flush=True)
    except Exception as e:
        print("ERR start_server:", e, flush=True)
    return None

bpy.app.timers.register(_start_mcp, first_interval=1.5)
