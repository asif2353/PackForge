"""Exercise the distributable ZIP, independent of the source import path."""
from pathlib import Path
import sys
import zipfile
import bpy
ROOT = Path(__file__).resolve().parents[1]
target = ROOT/'test-output'/'archive-install'
with zipfile.ZipFile(ROOT.parent/'packforge-0.1.0.zip') as archive:
    assert 'packforge/__init__.py' in archive.namelist()
    assert 'packforge/LICENSE' in archive.namelist()
    archive.extractall(target)
sys.path.insert(0,str(target))
import packforge
assert Path(packforge.__file__).is_relative_to(target)
packforge.register()
assert bpy.ops.packforge.create(kind='BOX') == {'FINISHED'}
for kind in ('BOTTLE','JAR'):
    for segments in (12,256):
        assert bpy.ops.packforge.create(kind=kind,segments=segments,
                                       width_mm=1,height_mm=2000,label_fraction=.85)=={'FINISHED'}
        assert len(bpy.context.object.data.polygons)==segments
        assert not bpy.context.object.data.validate()
packforge.unregister()
print('PACKFORGE ARCHIVE PASS: ZIP import, license, registration, creation and segment limits')
