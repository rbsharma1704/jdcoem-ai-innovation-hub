import json
frames = json.load(open("vibration_stream.json"))
alerts = [f for f in frames if f["rms_g"] > 1.5 or f["temp_c"] > 55.0]
print("Anomalies flagged:", alerts)
