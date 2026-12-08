import os
import bpy
import mathutils
from mathutils import Vector


class ObjWriter:
    COLLECTION_NAME = "POD Objects Collection"
    ARMATURE_NAME = "CharacterArmature"
    BONE_LENGTH = 1
    MATRIX_SIZE = 16

    def __init__(self, texture_directory):
        self.texture_directory = texture_directory
        self.texture_paths = self._index_textures()

    # ============================================================
    # ESCENA
    # ============================================================

    def obj_writer(self, pod_data):
        self.clean_scene()
        scene = bpy.context.scene
        scene_data = pod_data["Scene Data Block"][0]

        scene.render.fps = scene_data["FPS"]
        scene.frame_start = 1
        scene.frame_end = max(1, int(scene_data["Num. Frames"]))

        mesh_count = int(scene_data["Num. Mesh Nodes"])
        camera_count = int(scene_data["Num. Cameras"])
        light_count = int(scene_data["Num. Lights"])
        node_count = int(scene_data["Num. Nodes"])

        if mesh_count + camera_count + light_count != node_count:
            raise ValueError(
                f"Invalid POD node counts: {mesh_count} meshes, "
                f"{camera_count} cameras, {light_count} lights, "
                f"{node_count} total nodes."
            )

        nodes = scene_data["Node"]

        mesh_nodes = nodes[:mesh_count]
        camera_nodes = nodes[
            mesh_count:mesh_count + camera_count
        ]
        light_nodes = nodes[
            mesh_count + camera_count:
            mesh_count + camera_count + light_count
        ]

        if not mesh_nodes:
            print("No mesh nodes found.")
            return

        collection = scene.collection
        armature = self.create_armature(collection)

        meshes = scene_data["Mesh"]
        textures = scene_data["Texture"]
        materials = scene_data["Material"]

        for mesh in mesh_nodes:
            obj = self.create_mesh(mesh, meshes)
            collection.objects.link(obj)

            self.create_bone(scene, mesh, nodes, obj, armature)

            material = materials[int(mesh["Material Index"])]
            self.create_material(material, textures, obj)

        for camera in camera_nodes:
            print(camera["Node Name"])

        for light in light_nodes:
            print(light["Node Name"])


    def clean_scene(self):
        """Eliminar los objetos y datos de importaciones anteriores."""

        # 1. Eliminar TODOS los objetos, independientemente de su selección
        # o de la colección a la que estén enlazados.
        for obj in list(bpy.data.objects):
            bpy.data.objects.remove(obj, do_unlink=True)

        # 2. Eliminar los datablocks que ya no tienen usuarios.
        datablock_collections = (
            bpy.data.meshes,
            bpy.data.curves,
            bpy.data.armatures,
            bpy.data.cameras,
            bpy.data.lights,
            bpy.data.materials,
            bpy.data.actions,
            bpy.data.textures,
            bpy.data.particles,
            bpy.data.node_groups,
            bpy.data.collections,
            bpy.data.worlds,
            bpy.data.cameras,
        )

        for datablocks in datablock_collections:
            for datablock in list(datablocks):
                if datablock.users == 0:
                    datablocks.remove(datablock)

        # 3. Eliminar los datablocks huérfanos restantes.
        for _ in range(3):
            for datablocks in (
                bpy.data.meshes,
                bpy.data.curves,
                bpy.data.armatures,
                bpy.data.materials,
                bpy.data.actions,
                bpy.data.collections,
                bpy.data.cameras,
                bpy.data.lights,
                bpy.data.node_groups,
                bpy.data.worlds,
            ):
                for datablock in list(datablocks):
                    if datablock.users == 0:
                        datablocks.remove(datablock)

        print(
            "POD cleanup completed:",
            len(bpy.data.objects), "objects remaining,",
            len(bpy.data.meshes), "meshes remaining,",
            len(bpy.data.armatures), "armatures remaining."
        )


    # ============================================================
    # MALLA
    # ============================================================

    def create_mesh(self, mesh_node, meshes):
        mesh_data = meshes[int(mesh_node["Node Index"])]
        name = mesh_node["Node Name"]

        indices = mesh_data["Vertex Index List"]

        if len(indices) % 3:
            raise ValueError(
                f"Mesh {name!r}: index count is not divisible by 3."
            )

        faces = [
            tuple(indices[i:i + 3])
            for i in range(0, len(indices), 3)
        ]

        vertices = self.invert_coords(mesh_data["Vertex List"])
        normals = self.invert_coords(mesh_data["Normal List"])

        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], faces)
        mesh.update()

        if len(normals) == len(vertices) and normals:
            mesh.normals_split_custom_set_from_vertices(normals)

        uvs = mesh_data["UVW List"]

        if len(uvs) == len(vertices) and uvs:
            uv_layer = mesh.uv_layers.new(name="UVMap")

            for loop in mesh.loops:
                uv_layer.data[loop.index].uv = uvs[loop.vertex_index]

            if mesh.loops:
                try:
                    mesh.calc_tangents()
                except RuntimeError as exc:
                    print(f"Could not calculate tangents for {name}: {exc}")

        colours = mesh_data["Vertex Colour List"]

        if colours:
            colour_attr = mesh.color_attributes.new(
                name="Color",
                type="FLOAT_COLOR",
                domain="POINT",
            )

            for index, colour in enumerate(
                colours[:len(colour_attr.data)]
            ):
                colour_attr.data[index].color = colour

        return bpy.data.objects.new(name, mesh)

    # ============================================================
    # ARMATURE
    # ============================================================

    def create_armature(self, collection):
        if collection is None:
            raise RuntimeError(
                f"Scene collection not found."
            )

        armature_data = bpy.data.armatures.new(self.ARMATURE_NAME)
        armature = bpy.data.objects.new(
            self.ARMATURE_NAME,
            armature_data,
        )
        
        armature.show_in_front = True
        armature.display_type = 'WIRE'

        collection.objects.link(armature)
        return armature
    
    def recursive_animation_matrix(self, node, nodes):
        parent_index = int(node["Parent Index"])
        M = self.convert_pod_matrix(node["Animation Matrix"][:self.MATRIX_SIZE])
        M.transpose()
        
        if parent_index != -1:
            return self.recursive_animation_matrix(nodes[parent_index], nodes) @ M  
        else:
            return M 

    def create_bone(self, scene, node, nodes, obj, armature=None):
        if armature is None:
            armature = bpy.data.objects.get(self.ARMATURE_NAME)

        if armature is None or armature.type != "ARMATURE":
            raise RuntimeError("CharacterArmature not found.")

        animation = node["Animation Matrix"]

        if len(animation) < self.MATRIX_SIZE:
            raise ValueError(
                f"Node {node['Node Name']!r} has no animation matrix."
            )

        # Matriz de reposo: se conserva la conversión original.
        M0_parent = mathutils.Matrix.Identity(4)
        M0 = self.convert_pod_matrix(animation[:self.MATRIX_SIZE])
        M0.transpose()
    
        # Crear el hueso.
        bone_name = node["Node Name"] + "_Bone"
        view_layer = bpy.context.view_layer
        previous_active = view_layer.objects.active
        previous_selected = list(bpy.context.selected_objects)

        try:
            bpy.data.objects.update()
            bpy.ops.object.select_all(action="DESELECT")
            armature.select_set(True)
            view_layer.objects.active = armature
            bpy.ops.object.mode_set(mode="EDIT")

            bone = armature.data.edit_bones.new(bone_name)
            parent_index = int(node["Parent Index"])
            
            if parent_index != -1:
                parent_name = nodes[parent_index]["Node Name"] + "_Bone"
                parent = armature.data.edit_bones.get(parent_name)

                if parent is None:
                    raise ValueError(f"Parent bone {parent_name!r} does not exist.")

                bone.parent = parent
                M0_parent = self.recursive_animation_matrix(nodes[parent_index], nodes)

            #Aplicar la transformación global a los vértices.
            M0_global = M0_parent @ M0
            for vertex in obj.data.vertices:
                vertex.co = M0_global @ vertex.co
                
            location, rotation, _scale = M0_global.decompose()

            bone.head = location
            bone.tail = location + rotation @ Vector(
                (0, self.BONE_LENGTH, 0)
            )
            bone.use_deform = True
            
        finally:
            if armature.mode == "EDIT":
                bpy.ops.object.mode_set(mode="OBJECT")

            bpy.ops.object.select_all(action="DESELECT")

            for selected in previous_selected:
                if selected.name in bpy.data.objects:
                    selected.select_set(True)

            if (
                previous_active is not None
                and previous_active.name in bpy.data.objects
            ):
                view_layer.objects.active = previous_active

        # Animar el hueso.
        pose_bone = armature.pose.bones[bone_name]
        pose_bone.rotation_mode = "QUATERNION"

        M0_inv = M0.inverted()
        frame_count = len(animation) // self.MATRIX_SIZE

        for index in range(frame_count):
            frame = index + 1
            scene.frame_set(frame)

            start = index * self.MATRIX_SIZE
            Mi = self.convert_pod_matrix(
                animation[start:start + self.MATRIX_SIZE]
            )
            Mi.transpose()

            # Se mantiene exactamente el orden original.
            M_rel = M0_inv @ Mi
            
            pose_bone.matrix_basis = M_rel
            pose_bone.keyframe_insert("location", frame=frame, group=bone_name)
            pose_bone.keyframe_insert("rotation_quaternion", frame=frame, group=bone_name)
            pose_bone.keyframe_insert("scale", frame=frame, group=bone_name)

        # Vincular todos los vértices al hueso.
        group_name = bone_name
        group = obj.vertex_groups.get(group_name)

        if group is None:
            group = obj.vertex_groups.new(name=group_name)

        if obj.data.vertices:
            group.add(
                list(range(len(obj.data.vertices))),
                1.0,
                "REPLACE",
            )

        modifier = obj.modifiers.new("Armature", "ARMATURE")
        modifier.object = armature

    # ============================================================
    # MATERIALES Y TEXTURAS
    # ============================================================

    def _index_textures(self):
        """Indexar las texturas una sola vez, en lugar de buscar cada vez."""
        directory = self.texture_directory

        if not directory or not os.path.isdir(directory):
            return {}

        paths = {}

        for filename in os.listdir(directory):
            path = os.path.join(directory, filename)

            if os.path.isfile(path):
                key = os.path.splitext(filename)[0].casefold()
                paths.setdefault(key, path)

        return paths

    def create_material(self, material_block, textures, obj):
        name = material_block["Material Name"]
        material = bpy.data.materials.new(name=name)
        material.use_nodes = True

        nodes = material.node_tree.nodes
        links = material.node_tree.links
        nodes.clear()

        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        output = nodes.new("ShaderNodeOutputMaterial")

        links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

        texture_index = int(material_block["Diffuse Texture Index"])
        texture_name = textures[texture_index]["Texture Name"]
        texture_key = os.path.splitext(
            os.path.basename(texture_name)
        )[0].casefold()

        texture_path = self.texture_paths.get(texture_key)

        if texture_path:
            try:
                image = bpy.data.images.load(
                    texture_path,
                    check_existing=True,
                )
            except (RuntimeError, OSError) as exc:
                print(f"Could not load texture {texture_path!r}: {exc}")
            else:
                texture_node = nodes.new("ShaderNodeTexImage")
                texture_node.image = image

                links.new(
                    texture_node.outputs["Color"],
                    bsdf.inputs["Base Color"],
                )
        else:
            print(f"Texture not found: {texture_name!r}")

        obj.data.materials.clear()
        obj.data.materials.append(material)

    # ============================================================
    # CONVERSIONES POD
    # ============================================================

    @staticmethod
    def convert_pod_matrix(m):
        return mathutils.Matrix((
            ( m[0], -m[2], -m[1], -m[3]),
            (-m[8],  m[10], m[9],  m[11]),
            (-m[4],  m[6],  m[5],  m[7]),
            (-m[12], m[14], m[13], m[15]),
        ))

    @staticmethod
    def invert_coords(coords):
        return [(-x, z, y) for x, y, z in coords]