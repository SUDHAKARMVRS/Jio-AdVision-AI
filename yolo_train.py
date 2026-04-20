from ultralytics import YOLO

model = YOLO("yolov8s.pt")   # 👈 better balance than m

model.train(
    data= "E:\Jio_Advision\Object_detetion\data.yaml",
    epochs=150,
    imgsz=512,
    batch=4,
    device=0,
    workers=2,
    amp=True,
    cache=False,
    name="advision"
)