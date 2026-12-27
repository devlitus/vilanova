import bpy
from pathlib import Path
src=Path(bpy.data.filepath)
code=(src.parent/'trabajo/paseo.py').read_text(encoding='utf-8-sig')
compile(code,'Pasear.py','exec')
txt=bpy.data.texts['Pasear.py']
assert 'X=self.x+(u*f-v*r)' in txt.as_string()
txt.from_string(code)
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(src.with_name('Paseo AD.blend')),copy=True)
