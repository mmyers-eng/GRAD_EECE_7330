import socket
from time import time
import zlib, struct
import ml_comm.ml_response as ml_response
import serial

#interface Class for ML Communication
class MLCommInterface:
    def __init__(self):
        pass

    def doTransfer(self, txData:bytes, expectedRxLen:int, timeout_s=200) -> ml_response.MLResponse:
        pass

class MLCommSerial(MLCommInterface):
    def __init__(self, port:str, baud:int):
        self.port = port
        self.baud = baud

    def doTransfer(self, txData:bytes, expectedRxLen:int, timeout_s=200) -> ml_response.MLResponse:
        response = ml_response.MLResponse()
        packet = build_packet(txData)  # Ensure the packet is built correctly before sending
        with serial.Serial(self.port, self.baud, timeout=timeout_s) as ser:
            #time transmit time
            start_time = time()
            ser.write(packet)
            response.setTransmitTime(time() - start_time)
            # time receive time
            start_time = time()
            rxData = ser.read(expectedRxLen)
            response.setInferenceTime(time() - start_time)
            if len(rxData) < expectedRxLen:
                raise RuntimeError("Serial read timeout or incomplete data")
            response.setResponse(rxData)
            return response

class MLCommSocket(MLCommInterface):
    def __init__(self, ip:str, port:int):
        self.ip = ip
        self.port = port

    def doTransfer(self, txData:bytes, expectedRxLen:int, timeout_s=200) -> ml_response.MLResponse:
        #connect to the socket
        response = ml_response.MLResponse()
        packet = build_packet(txData)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((self.ip, self.port))
        #time transmit time
        start_time = time.time()
        self.sock.sendall(packet)
        response.setTransmitTime(time.time() - start_time)

        self.sock.settimeout(timeout_s)
        rxData = b''
        #start time for inference time
        start_time = time.time()
        while len(rxData) < expectedRxLen:
            chunk = self.sock.recv(expectedRxLen - len(rxData))
            if not chunk:
                raise RuntimeError("Socket connection broken")
            rxData += chunk
        response.setInferenceTime(time.time() - start_time)
        #disconnect from the socket
        self.sock.close()
       
        response.setResponse(rxData)
        return response

def build_packet(payload: bytes) -> bytes:
    """
    Constructs a packet matching the C++ PacketFrame layout:
    - Magic bytes: 0xCE, 0xEC, 0xDE, 0xED
    - Length: u32 (little-endian)
    - Payload: raw bytes
    - CRC: u32 (little-endian) computed over magic + len + payload
    """
    magic = b"\xCE\xEC\xDE\xED"
    
    length = len(payload)
    if length > 4096:
        raise ValueError(f"Payload length {length} exceeds MaxLen (1024)")
    
    header = magic + struct.pack("<I", length)
    packet_without_crc = header + payload
    
    # Calculate CRC-32 (standard IEEE format, masked to unsigned 32-bit)
    crc_val = zlib.crc32(packet_without_crc) & 0xFFFFFFFF
    crc_bytes = struct.pack("<I", crc_val)
    
    return packet_without_crc + crc_bytes
