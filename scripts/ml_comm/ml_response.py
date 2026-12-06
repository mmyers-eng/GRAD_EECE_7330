# stores and parses the results of a machine learning inference request
# along with transmit and inference times for the request
class MLResponse:
    def __init__(self):
        self.transmitTime_s = 0.0
        self.inferenceTime_s = 0.0
    def setTransmitTime(self, time_s: float):
        self.transmitTime_s = time_s
    def setInferenceTime(self, time_s: float):
        self.inferenceTime_s = time_s
    def setResponse(self, responseBytes: bytes):
        self.responseBytes = responseBytes

 
def decodeScores(imgBytes: bytes) -> list[tuple[str, float]]: 
        labels = ["airplane", 
                  "automobile", 
                  "bird", 
                  "cat", 
                  "deer",
                  "dog", 
                  "frog", 
                  "horse", 
                  "ship", 
                  "truck"]
        # Interpret bytes as signed int8 (-128..127)
        intVals = memoryview(imgBytes).cast("b")
        scores = []
        for i, q in enumerate(intVals):
            prob = (q + 128) * 0.00390625
            label = labels[i] if i < len(labels) else f"class_{i}"
            print(f"category {label}, prob {prob:.6f}")
            scores.append((label, prob))
        return scores

def convertImgResp(resp: MLResponse) -> dict:
        return {
            "transmitTime_s": resp.transmitTime_s,
            "inferenceTime_s": resp.inferenceTime_s,
            "responseBytes": resp.responseBytes,
            "scores": decodeScores(resp.responseBytes)
        }
        