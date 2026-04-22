import h5py

with h5py.File("sentiment_model.h5", "r") as f:
    print("OK")