from ..utils.utils import *

identifiers = {
    1000 : ("POD Version Block", read_null_terminated_string, False),
    1001 : ("Scene Data Block", None, None),
    1002 : ("Export Options", read_null_terminated_string, False),
    1003 : ("History Block", read_null_terminated_string, False),

    2000 : ("Clear Colour", process_32_bit_real_number_array, True), # Colour
    2001 : ("Ambient Colour", process_32_bit_real_number_array, True), # Colour
    2002 : ("Num. Cameras", read_unsigned_32_bit_int, True), 
    2003 : ("Num. Lights", read_unsigned_32_bit_int, True),
    2004 : ("Num. Meshes", read_unsigned_32_bit_int, True), 
    2005 : ("Num. Nodes", read_unsigned_32_bit_int, True), 
    2006 : ("Num. Mesh Nodes", read_unsigned_32_bit_int, True),
    2007 : ("Num. Textures", read_unsigned_32_bit_int, True), 
    2008 : ("Num. Materials", read_unsigned_32_bit_int, True),
    2009 : ("Num. Frames", read_unsigned_32_bit_int, True),
    2010 : ("Camera", None, None), 
    2011 : ("Light", None, None), 
    2012 : ("Mesh", None, None), 
    2013 : ("Node", None, None),  
    2014 : ("Texture", None, None),  
    2015 : ("Material", None, None), 
    2016 : ("Scene Flags", read_unsigned_32_bit_int, True), 
    2017 : ("FPS", read_unsigned_32_bit_int, True),
    
    # MATERIAL BLOCKS
    3000 : ("Material Name", read_null_terminated_string, True),
    3001 : ("Diffuse Texture Index", read_signed_32_bit_int, True),
    3002 : ("Material Opacity", read_float_or_fixed, True), # Float/Fixed
    3003 : ("Ambient Colour", process_32_bit_real_number_array, True), # Float/Fixed Array
    3004 : ("Diffuse Colour", process_32_bit_real_number_array, True), # Float/Fixed Array
    3005 : ("Specular Colour", process_32_bit_real_number_array, True), # Float/Fixed Array
    3006 : ("Shininess", read_float_or_fixed, True), # Float/Fixed
    3007 : ("Effect File Name", read_null_terminated_string, True),
    3008 : ("Effect Name", read_null_terminated_string, True),
    3009 : ("Ambient Texture Index", read_signed_32_bit_int, True),
    3010 : ("Specular Colour Texture Index ", read_signed_32_bit_int, True),
    3011 : ("Specular Level Texture Index", read_signed_32_bit_int, True),
    3012 : ("Bump Map Texture Index", read_signed_32_bit_int, True),
    3013 : ("Emissive Texture Index", read_signed_32_bit_int, True),
    3014 : ("Glossiness Texture Index", read_signed_32_bit_int, True),
    3015 : ("Opacity Texture Index", read_signed_32_bit_int, True),
    3016 : ("Reflection Texture Index", read_signed_32_bit_int, True),
    3017 : ("Refraction Texture Index", read_signed_32_bit_int, True),
    3018 : ("Blending RGB Source Value ", read_signed_32_bit_int, True), 
    3019 : ("Blending Alpha Source Value", read_unsigned_32_bit_int, True), # Lista de valores admitidos
    3020 : ("Blending RGB Destination Value", read_unsigned_32_bit_int, True), # Lista de valores admitidos
    3021 : ("Blending RGB Destination Value", read_unsigned_32_bit_int, True), # Lista de valores admitidos
    3022 : ("Blending RGB Operation", read_unsigned_32_bit_int, True), # Lista de valores admitidos
    3023 : ("Blending Alpha Operation", read_unsigned_32_bit_int, True), # Lista de valores admitidos
    3024 : ("Blending RGBA Colour", process_32_bit_real_number_array, True), # Float/Fixed
    3025 : ("Blending Factor Array", process_32_bit_real_number_array, True), # Float/Fixed
    3026 : ("Material Flags", read_unsigned_32_bit_int, True), # Lista de valores admitidos
    3027 : ("User Data", return_hex_data, True), # Float/Fixed
    3028 : ("Metallicity", read_float, True),
    3029 : ("Roughness", read_float, True), # Float/Fixed
    3030 : ("IOR", read_float, True), # Float
    3032 : ("Reflectivity", read_float, True), # Float
    3033 : ("SubSurface Scattering", read_float, True), # Float
    3034 : ("SubSurface Scattering Depth", read_float, True), # Float
    3035 : ("SubSurface Scattering Colour", read_float, True), # Float Array
    3036 : ("Emission", read_float, True), # Float/Fixed
    3037 : ("Emission Luminance", read_float, True), # Float/Fixed
    3040 : ("Metallicity Texture Index", read_signed_32_bit_int, True), 
    3041 : ("Roughness Texture Index", read_signed_32_bit_int, True), 
    
    # TEXTURE BLOCKS
    4000 : ("Texture Name", read_null_terminated_string, True), 
    
    # NODE BLOCKS
    5000 : ("Node Index", read_signed_32_bit_int, True), 
    5001 : ("Node Name", read_null_terminated_string, True), 
    5002 : ("Material Index", read_signed_32_bit_int, True), 
    5003 : ("Parent Index", read_signed_32_bit_int, True), 
    5007 : ("Animation Position", process_32_bit_real_number_array, True), 
    5008 : ("Animation Rotation", process_32_bit_real_number_array, True),
    5009 : (),
    5010 : (),
    5011 : ("Animation Matrix", process_32_bit_real_number_array, True),
    5012 : ("Animation Flags", read_unsigned_32_bit_int, True), 
    5013 : ("Animation Position Index", process_signed_32_bit_int_array, True), 
    5014 : ("Animation Rotation Index", process_signed_32_bit_int_array, True),
    5015 : ("Animation Scale Index", process_signed_32_bit_int_array, True),
    5016 : ("Animation Matrix Index", process_signed_32_bit_int_array, True),
    5017 : ("User Data", return_hex_data, True),
    5018 : (),
    5019 : ("Animation Scale", process_32_bit_real_number_array, True),
    
    # MESH BLOCKS
    6000 : ("Num. Vertices", read_unsigned_32_bit_int, True), 
    6001 : ("Num. Faces", read_unsigned_32_bit_int, True), 
    6002 : ("Num. UVW Channels", read_unsigned_32_bit_int, True), 
    6003 : ("Vertex Index List", process_pod_data_block, True), # POD Data block
    6004 : ("Strip Length", process_unsigned_32_bit_int_array, True), 
    6005 : ("Num. Strip", read_unsigned_32_bit_int, True), 
    6006 : ("Vertex List", process_pod_data_block, True), # POD Data Block
    6007 : ("Normal List", process_pod_data_block, True), # POD Data Block
    6008 : ("Tangent List", process_pod_data_block, True), # POD Data Block
    6009 : ("Binormal List", process_pod_data_block, True), # POD Data Block
    6010 : ("UVW List", process_uvw_list, True), # POD Data Block
    6011 : ("Vertex Colour List", process_pod_data_block, True),  #POD Data Block
    6012 : ("Bone Index List", process_pod_data_block, True), # POD Data Block
    6013 : ("Bone Weights", process_pod_data_block, True), # POD Data Block
    6014 : ("Interleaved Data List", process_intervealed_data_list, False), 
    6015 : ("Bone Batch Index List", process_unsigned_32_bit_int_array, True), 
    6016 : ("Num. Bone Indices per Batch", process_unsigned_32_bit_int_array, True), 
    6017 : ("Bone Offset per Batch", process_unsigned_32_bit_int_array, True), 
    6018 : ("Max. Num. Bones per Batch", read_unsigned_32_bit_int, True), 
    6019 : ("Num. Bone Batches", read_unsigned_32_bit_int, True), 
    6020 : ("Unpack Matrix", process_float_array, True), 
    6021 : ("Mesh Type", read_unsigned_32_bit_int, True),
    6022 : ("Adjacency Index List", process_pod_data_block, True), # POD Data Block
    
    # LIGHT BLOCKS
    7000 : ("Target Object Index ", read_unsigned_32_bit_int, True),
    7001 : ("Light Colour", process_32_bit_real_number_array, True),
    7002 : ("Light Type", read_unsigned_32_bit_int, True),
    7003 : ("Constant Attenuation", read_float, True),
    7004 : ("Linear Attenuation", read_float, True),
    7005 : ("Quadratic Attenuation", read_float, True),
    7006 : ("Falloff Angle", read_float, True),
    7007 : ("Falloff Exponent ", read_float, True),
    
    # CAMERA BLOCKS
    8000 : ("Target Object Index", read_unsigned_32_bit_int, True),
    8001 : ("Field of View", read_float, True),
    8002 : ("Far Plane", read_float, True),
    8003 : ("Near Plane", read_float, True),
    8004 : ("FOV Animation", process_32_bit_real_number_array, True)
}