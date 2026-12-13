import unreal
out = open("C:/Users/rishi/Downloads/AAACutscene/probe_rt_out.txt", "w")
def cv(n):
    try:
        return unreal.SystemLibrary.get_console_variable_int_value(n)
    except Exception as e:
        return "ERR " + str(e)[:60]
for n in ("r.RayTracing", "r.PathTracing", "r.Lumen.HardwareRayTracing", "r.Lumen.DiffuseIndirect.Allow", "r.DynamicGlobalIlluminationMethod", "r.Shadow.Virtual.Enable", "r.Nanite", "r.GenerateMeshDistanceFields"):
    out.write(f"{n} = {cv(n)}\n")
out.write("PT pass class: " + str(getattr(unreal, "MoviePipelineDeferredPass_PathTracer", None)) + "\n")
out.write("RHI: " + str(unreal.SystemLibrary.get_console_variable_int_value("r.D3D12.DXR")) + "\n" if hasattr(unreal.SystemLibrary, "get_console_variable_int_value") else "")
out.close()
