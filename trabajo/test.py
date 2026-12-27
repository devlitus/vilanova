import bpy
from pathlib import Path
exec(compile(bpy.data.texts['Pasear.py'].as_string(),'Pasear.py','exec'),{'__name__':'__main__'})
def shot():
 with bpy.context.temp_override(window=bpy.context.window_manager.windows[0]):
  bpy.ops.screen.screenshot(filepath=str(Path('trabajo/test.png').resolve()))
 bpy.ops.wm.quit_blender()
bpy.app.timers.register(shot,first_interval=7)


