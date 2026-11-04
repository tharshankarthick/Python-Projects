import os
from PIL import Image

folder=input("Enter path of the Image: ")
os.makedirs("resized",exist_ok=True)

for filename in os.listdir(folder):
    if filename.lower().endswith((".jpg",".jpeg",".png")):
        img=Image.open(f"{folder}/{filename}")
        img.resize((800,600)).save(f"resized/{filename}")
print("Image resized")
