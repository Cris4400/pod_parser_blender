import os
import bpy
from ..pod_logic.pod_reader import PodReader
from ..pod_logic.pod_processor import PodProcessor
from ..writer.obj_writer import ObjWriter

class ImporterPodFileOperator(bpy.types.Operator):
    bl_idname = "importer.pod"
    bl_label = "PowerVR POD File Importer"
    bl_options = {'REGISTER', 'UNDO'}

    # Propiedad para el archivo POD
    filepath: bpy.props.StringProperty(
        name="POD File",
        description="POD file to import",
        subtype='FILE_PATH',
    )

    # Propiedad opcional para la carpeta de texturas dentro del mismo diálogo
    texture_directory: bpy.props.StringProperty(
        name="Texture Directory",
        description="Directory containing textures (optional)",
        subtype='DIR_PATH',
    )

    filter_glob: bpy.props.StringProperty(
        default="*.pod",
        options={'HIDDEN'}
    )

    def execute(self, context):
        if not self.filepath:
            self.report({'ERROR'}, "No file selected.")
            return {'CANCELLED'}

        # Si no se especifica una carpeta de texturas, usar la carpeta del archivo POD
        tex_dir = self.texture_directory
        if not tex_dir:
            tex_dir = os.path.dirname(self.filepath)

        try:
            # Ejecutar el flujo de lectura, procesamiento y escritura de una sola vez
            pod_data = PodReader(input_file=self.filepath).read_pod_file()
            processed_data = PodProcessor().process_pod_data(pod_data)
            ObjWriter(tex_dir).obj_writer(processed_data)
            
            self.report({'INFO'}, "POD file imported successfully!")
        except Exception as exc:
            self.report({'ERROR'}, f"Error importing POD: {exc}")
            import traceback
            traceback.print_exc()
            return {'CANCELLED'}

        return {'FINISHED'}

    def invoke(self, context, event):
        # Abrir el explorador de archivos directamente de forma limpia
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}