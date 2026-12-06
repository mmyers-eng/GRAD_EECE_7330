import pickle



def get_image_by_index(index: int) -> tuple[bytes, str]:
    '''
    Returns the image at the specified index from the CIFAR-10 dataset along with its label.
    '''
    with open("cifar-10-batches-py/batches.meta", "rb") as mf:
        meta = pickle.load(mf, encoding="bytes")

    with open("cifar-10-batches-py/data_batch_1", "rb") as bf:
        batch = pickle.load(bf, encoding="bytes")

    if index < 0 or index >= len(batch[b"labels"]):
        raise IndexError(f"Index {index} is out of bounds for CIFAR-10 dataset.")

    q_bytes = convert_image_for_tf(batch[b"data"][index])
    label = meta[b"label_names"][batch[b"labels"][index]].decode()
    return(bytes(q_bytes), label)


def convert_image_for_tf(cifar_image: bytes) -> bytes:
    img_chw = cifar_image.reshape(3, 32, 32)
    img_hwc = img_chw.transpose(1, 2, 0)
    # Convert uint8 [0..255] -> int8 [-128..127] in HWC order
    q_bytes = [(int(v) - 128) & 0xFF for v in img_hwc.reshape(-1)]
    return bytes(q_bytes)