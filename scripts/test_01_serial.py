#sends 25 images to a serial target and prints the results
#including the transmit and inference times for each image
import ml_comm.ml_comm as mlc
import ml_data.ml_cifar as mlcifar
from ml_comm.ml_response import convertImgResp
#create a logger that will save test output and messages to a file
#in the current directory and print to stdout
import logging
logging.basicConfig(filename='test_serial.log', level=logging.INFO, format='%(asctime)s - %(message)s')
logging.getLogger().addHandler(logging.StreamHandler())

def test_serial(port:str, baud:int, n_images:int):
    comm = mlc.MLCommSerial(port, baud)
    for i in range(n_images):
        img_bytes, img_label = mlcifar.get_image_by_index(i)
        logging.info(f"Sending image {i} with label {img_label}")
        try:
            response = comm.doTransfer(img_bytes, expectedRxLen=10)
            logging.info(f"Transmit time: {response.transmitTime_s:.6f}s, Inference time: {response.inferenceTime_s:.6f}s")
            logging.info(f"Response bytes: {response.responseBytes}")
            #logging.info(print(dict(response.to_dict())))
            logging.info(print(dict(convertImgResp(response))))
        except Exception as e:
            logging.error(f"Error during transfer: {e}")

if __name__ == "__main__":
    test_serial(port="/dev/ttyUSB0", baud=115200, n_images=25)
