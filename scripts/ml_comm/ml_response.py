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

class MLResponseImage(MLResponse):
    def __init__(self, label: str):
        super().__init__()
        self.label = label
        self.responseBytes = b''
    def setResponse(self, responseBytes: bytes):
        self.responseBytes = responseBytes

    def decodeScores(self): 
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
        intVals = memoryview(self.responseBytes).cast("b")
        scores = []
        for i, q in enumerate(intVals):
            prob = (q + 128) * 0.00390625
            label = labels[i] if i < len(labels) else f"class_{i}"
            print(f"category {label}, prob {prob:.6f}")
            scores.append((label, prob))
        return scores

    def to_dict(self):
        return {
            "label": self.label,
            "transmitTime_s": self.transmitTime_s,
            "inferenceTime_s": self.inferenceTime_s,
            "responseBytes": self.responseBytes,
            "scores": self.decodeScores()
        }
        