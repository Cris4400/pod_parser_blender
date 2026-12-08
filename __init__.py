import bpy

from .operators.importer_pod import ImporterPodFileOperator

def menu_func(self, context):
    self.layout.operator(
        ImporterPodFileOperator.bl_idname,
        text=ImporterPodFileOperator.bl_label
    )

def register():
    bpy.utils.register_class(ImporterPodFileOperator)
    bpy.types.TOPBAR_MT_file_import.append(menu_func)

def unregister():
    bpy.types.TOPBAR_MT_file_import.remove(menu_func)
    bpy.utils.unregister_class(ImporterPodFileOperator)

if __name__ == "__main__":
    register()