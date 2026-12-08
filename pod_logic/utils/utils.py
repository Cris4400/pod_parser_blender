import struct

def split_byte_array(size, data):
    to_return = []
    length = len(data)
    begining = 0
    end = size
    
    while end <= length:
        to_return.append(data[begining:end])
        begining = end
        end += size
    
    return to_return

def read_float_or_fixed(options_map, data):
    return read_fixed_1616(data) if int(options_map.get("bFixedPoint", "0")) else read_float(data)

def read_float(data):
    return struct.unpack('<f', data)[0]

def read_fixed_1616(data):
    return read_unsigned_32_bit_int(data)/pow(2, 16)

def read_unsigned_32_bit_int(data):
    return struct.unpack('<I', data)[0]

def read_signed_32_bit_int(data):
    return struct.unpack('<i', data)[0]

def read_unsigned_short(data):
    return struct.unpack('<H', data)[0]

def read_normalised_unsigned_short(data):
    ushort = read_unsigned_short(data)
    return ushort/65535.0

def read_signed_short(data):
    return struct.unpack('<h', data)[0]

def read_normalised_short(data):
    short = read_signed_short(data)
    return short/32767.0

def read_signed_byte(data):
    return struct.unpack('<b', data)[0]

def read_normalised_byte(data):
    byte = read_signed_byte(data)
    return byte/127.0

def read_unsigned_byte(data):
    return struct.unpack('<B', data)[0]

def read_normalised_unsigned_byte(data):
    ubyte = read_unsigned_byte(data)
    return ubyte/255.0

def read_null_terminated_string(data):
    return data[0:-1].decode("utf-8")

def process_32_bit_real_number_array(options_map, data):        
    splited_array = split_byte_array(4, data)
    toret = []
    for pos in splited_array:
        toret.append(read_float_or_fixed(options_map, pos))
        
    return toret

def process_signed_32_bit_int_array(data):
    splited_array = split_byte_array(4, data)
    toret = []
    for pos in splited_array:
        toret.append(read_signed_32_bit_int(pos))
        
    return toret

def process_unsigned_32_bit_int_array(data):
    splited_array = split_byte_array(4, data)
    toret = []
    for pos in splited_array:
        toret.append(read_unsigned_32_bit_int(pos))
        
    return toret

def process_float_array(data):
    splited_array = split_byte_array(4, data)
    toret = []
    for pos in splited_array:
        toret.append(read_float(pos))
        
    return toret

def process_export_options(options_map, data):
    toret = read_null_terminated_string(data)

    splited_options = toret.split("\n")[0:-1]
    for option in splited_options:    
        processed_option = option.split("=")
        options_map[processed_option[0]] = processed_option[1]
        
    return toret

def read_argb(data):
    splited = split_byte_array(1, data)
    return [read_unsigned_byte(split) for split in splited]

def read_rgba(data):
    split = split_byte_array(1, data)
    fixed_split = split[-1]
    fixed_split.append(split[0:-1])
    return [read_unsigned_byte(split) for split in fixed_split]

def read_dec3n(data):
    uint = read_unsigned_32_bit_int(data)
    x = uint & 0x3FF
    y = (uint >> 10) & 0x3FF
    z = (uint >> 20) & 0x3FF
    
    if (x >= 512): 
        x -= 1024
        
    if (y >= 512): 
        y -= 1024
        
    if (z >= 512):
        z -= 1024
    
    return [x / 511.0, y / 511.0, z / 511.0]

def process_uvw_list(options_map, data):
    to_return = process_pod_data_block(options_map, data)
    
    if int(options_map.get("bFlipTextureV", "0")):
        for uvw in to_return:
            v_value = uvw[1]
            uvw[1] = 1 - v_value
    
    return to_return

def process_intervealed_data_list(options_map, data):
    options_map["Interleaved Data List"] = data
    return data

def return_hex_data(data):
    return data

pod_data_block_ids = {
    9000 : ("Data Type",       read_unsigned_32_bit_int), 
    9001 : ("Num. Components", read_unsigned_32_bit_int), 
    9002 : ("Stride",          read_unsigned_32_bit_int), 
    9003 : ("Data",            return_hex_data)   
}

pod_data_block_type = {
    0 : None,
    1 : (read_float,                     4),
    2 : (read_unsigned_32_bit_int,       4),
    3 : (read_unsigned_short,            2),
    4 : (read_rgba,                      4),
    5 : (read_argb,                      4),
    6 : (read_argb,                      4), 
    7 : (read_argb,                      4),  
    8 : (read_dec3n,                     4),
    9 : (read_fixed_1616,                4),
    10: (read_unsigned_byte,             4),
    11: (read_signed_short,              2),
    12: (read_normalised_short,          2),
    13: (read_signed_byte,               1),
    14: (read_normalised_byte,           1),
    15: (read_normalised_unsigned_byte,  1),
    16: (read_normalised_unsigned_short, 2),
    17: (read_unsigned_32_bit_int,       4)
}

def process_pod_data_block(options_map, pod_data_block):
    interleaved_data = options_map["Interleaved Data List"]    
    
    temp_pod = {}
    pod_data_block_map = pod_data_block[0]
    
    for key in pod_data_block_map:
        result_tuple = pod_data_block_ids.get(key, None)
        
        if not result_tuple:
            continue
        
        block_name     = result_tuple[0]
        block_function = result_tuple[1]
        temp_pod[block_name] = block_function(pod_data_block_map[key])
        
    data_type =      temp_pod["Data Type"]
    num_components = temp_pod["Num. Components"]
    stride =         temp_pod["Stride"]
    data =           temp_pod["Data"]
    
    to_return = []
    result_tuple = pod_data_block_type.get(data_type, None)
    if not result_tuple:
        return to_return 

    if stride == 0:
        return to_return
    
    block_function = result_tuple[0]
    data_length    = result_tuple[1]
    
    if len(data) == 4:
        initial_pos = read_unsigned_32_bit_int(data)
        n_pos = initial_pos
        i = 1
        to_read_length = data_length * num_components
        while(n_pos < len(interleaved_data)):
            splited = split_byte_array(data_length, interleaved_data[n_pos:n_pos+to_read_length])
            to_return.append([block_function(split) for split in splited])
            n_pos = initial_pos + i * stride
            i += 1
    else:
        splited = split_byte_array(stride, data)
        to_return = [block_function(split) for split in splited]

    return to_return